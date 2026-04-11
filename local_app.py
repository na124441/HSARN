import argparse
import asyncio
import json
import mimetypes
import os
import queue
import socket
import subprocess
import sys
import threading
import time
from dataclasses import asdict
from datetime import datetime
from pathlib import Path
from typing import Any, AsyncIterator, Iterable, Optional

import httpx
import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse, PlainTextResponse, StreamingResponse

from hsarn.risk_assessment_engine.config.settings import load_policy
from hsarn_api import router_v1

HOST = "127.0.0.1"
PORT = 8000
RISK_ENGINE_PORT = 8001

BRIDGE_TAG = '<script src="/desktop-api/bridge.js"></script>'
BRIDGE_JS = r"""
(() => {
  if (window.electronAPI) {
    return;
  }

  const listeners = {
    "update-graph": new Set(),
    "log-message": new Set(),
  };

  let source = null;

  function ensureEventStream() {
    if (source) {
      return;
    }

    source = new EventSource("/desktop-api/events");

    Object.keys(listeners).forEach((eventName) => {
      source.addEventListener(eventName, (event) => {
        let payload = null;
        try {
          payload = JSON.parse(event.data);
        } catch (error) {
          console.error("Failed to parse event payload", error);
          return;
        }

        listeners[eventName].forEach((callback) => {
          try {
            callback(payload);
          } catch (callbackError) {
            console.error("Event callback failed", callbackError);
          }
        });
      });
    });

    source.onerror = () => {
      if (source) {
        source.close();
      }
      source = null;
      setTimeout(ensureEventStream, 1000);
    };
  }

  async function invoke(route, payload) {
    const response = await fetch(`/desktop-api/${route}`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(payload ?? {}),
    });

    if (!response.ok) {
      const text = await response.text();
      throw new Error(text || `Request failed: ${response.status}`);
    }

    return response.json();
  }

  function subscribe(eventName, callback) {
    ensureEventStream();
    listeners[eventName].add(callback);
    return () => listeners[eventName].delete(callback);
  }

  ensureEventStream();

  window.electronAPI = {
    submitSensorData: (data) => invoke("submit-sensor-data", data),
    buildWorldModel: () => invoke("build-world-model"),
    ingestData: () => invoke("ingest-data"),
    calculateRisk: () => invoke("calculate-risk"),
    evaluateRisk: (data) => invoke("evaluate-risk", data),
    getAutonomyPolicy: () => invoke("get-autonomy-policy"),
    exportGraph: () => invoke("export-graph"),
    evaluate: (args) => invoke("evaluate", args),
    onUpdateGraph: (callback) => subscribe("update-graph", callback),
    onLogMessage: (callback) => subscribe("log-message", callback),
  };
})();
"""


def project_root() -> Path:
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS)
    return Path(__file__).resolve().parent


def extract_json_blob(raw_text: str) -> Any:
    text = raw_text.strip()
    if not text:
        raise ValueError("No output returned by process.")

    json_start = text.find("{")
    if json_start == -1:
        raise ValueError(f"No JSON payload found in output: {text}")

    return json.loads(text[json_start:])


def wait_for_port(host: str, port: int, timeout: float = 15.0) -> bool:
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            with socket.create_connection((host, port), timeout=1.0):
                return True
        except OSError:
            time.sleep(0.25)
    return False


def build_pythonpath(*paths: Path) -> str:
    parts = [str(path) for path in paths if path]
    existing = os.environ.get("PYTHONPATH")
    if existing:
        parts.append(existing)
    return os.pathsep.join(parts)


class DesktopEventBus:
    def __init__(self) -> None:
        self._listeners: set[queue.Queue[dict[str, Any]]] = set()
        self._lock = threading.Lock()

    def subscribe(self) -> queue.Queue[dict[str, Any]]:
        listener: queue.Queue[dict[str, Any]] = queue.Queue()
        with self._lock:
            self._listeners.add(listener)
        return listener

    def unsubscribe(self, listener: queue.Queue[dict[str, Any]]) -> None:
        with self._lock:
            self._listeners.discard(listener)

    def publish(self, event_name: str, payload: Any) -> None:
        message = {"event": event_name, "payload": payload}
        with self._lock:
            listeners = list(self._listeners)
        for listener in listeners:
            listener.put_nowait(message)


class BackgroundServiceManager:
    def __init__(self, root: Path, event_bus: DesktopEventBus) -> None:
        self.root = root
        self.event_bus = event_bus
        self._processes: dict[str, subprocess.Popen[str]] = {}
        self._lock = threading.Lock()

    def get_python_executable(self) -> str:
        venv_python = self.root / ".venv" / "Scripts" / "python.exe"
        if venv_python.exists():
            return str(venv_python)
        return sys.executable or "python"

    def start(self) -> None:
        with self._lock:
            if self._processes:
                return

            python = self.get_python_executable()
            shared_pythonpath = build_pythonpath(self.root)

            self._start_process(
                "Risk Engine",
                [python, "-m", "hsarn.risk_assessment_engine.main"],
                cwd=self.root,
                env={"PYTHONPATH": shared_pythonpath},
            )

            if wait_for_port(HOST, RISK_ENGINE_PORT, timeout=15.0):
                self.event_bus.publish("log-message", "Risk engine online on port 8001.")
            else:
                self.event_bus.publish(
                    "log-message",
                    "Risk engine is still starting. Some risk API calls may briefly fail.",
                )

            self._start_process(
                "World Model Stream",
                [python, str(self.root / "world_model_builder" / "run.py")],
                cwd=self.root / "world_model_builder",
                env={"PYTHONPATH": build_pythonpath(self.root, self.root / "world_model_builder" / "src")},
            )
            self.event_bus.publish("log-message", "Background services started.")

    def stop(self) -> None:
        with self._lock:
            processes = list(self._processes.items())
            self._processes.clear()

        for name, process in processes:
            if process.poll() is None:
                try:
                    process.terminate()
                    process.wait(timeout=5)
                except Exception:
                    process.kill()
            self.event_bus.publish("log-message", f"{name} stopped.")

    def _start_process(
        self,
        name: str,
        args: list[str],
        cwd: Path,
        env: Optional[dict[str, str]] = None,
    ) -> None:
        process_env = os.environ.copy()
        process_env.update({key: str(value) for key, value in (env or {}).items()})

        process = subprocess.Popen(
            args,
            cwd=str(cwd),
            env=process_env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            errors="replace",
            bufsize=1,
        )
        self._processes[name] = process
        self.event_bus.publish("log-message", f"Starting {name}...")

        threading.Thread(
            target=self._stream_process_output,
            args=(name, process.stdout),
            daemon=True,
        ).start()
        threading.Thread(
            target=self._stream_process_output,
            args=(name, process.stderr),
            daemon=True,
        ).start()

    def _stream_process_output(self, name: str, stream: Optional[Iterable[str]]) -> None:
        if stream is None:
            return
        for line in stream:
            message = line.strip()
            if message:
                self.event_bus.publish("log-message", f"[{name}] {message}")


class DesktopBridge:
    def __init__(self, root: Path, event_bus: DesktopEventBus, services: BackgroundServiceManager) -> None:
        self.root = root
        self.event_bus = event_bus
        self.services = services

    def submit_sensor_data(self, payload: dict[str, Any]) -> dict[str, Any]:
        data_dir = self.root / "data"
        data_dir.mkdir(parents=True, exist_ok=True)
        file_path = data_dir / "sensor_data.json"

        existing_data: list[dict[str, Any]] = []
        if file_path.exists():
            raw = file_path.read_text(encoding="utf-8").strip()
            if raw:
                existing_data = json.loads(raw)

        record = {**payload, "timestamp": datetime.utcnow().isoformat()}
        existing_data.append(record)
        file_path.write_text(json.dumps(existing_data, indent=4), encoding="utf-8")
        self.event_bus.publish("log-message", "Sensor payload persisted to data/sensor_data.json.")

        script_path = self.root / "HCI" / "run_pipeline.py"
        code, stdout, stderr = self._run_command(
            [self.services.get_python_executable(), str(script_path), json.dumps(payload)],
            cwd=self.root,
        )

        if stderr.strip():
            self.event_bus.publish("log-message", f"[Pipeline] {stderr.strip()}")

        if code != 0:
            return {
                "success": False,
                "message": "Pipeline execution failed",
                "logs": stderr.strip() or stdout.strip(),
            }

        try:
            result = extract_json_blob(stdout)
        except Exception as exc:
            return {
                "success": False,
                "message": f"Failed to parse pipeline output: {exc}",
                "logs": stdout.strip(),
            }

        if result.get("error"):
            return {"success": False, "message": result["error"]}

        return {
            "success": True,
            "message": "Pipeline executed successfully",
            "full_result": result,
        }

    def build_world_model(self) -> dict[str, Any]:
        script_path = self.root / "world_model_builder" / "src" / "world_model_builder" / "main.py"
        self.event_bus.publish("log-message", "Starting world model builder...")
        code, stdout, stderr = self._run_command(
            [self.services.get_python_executable(), str(script_path)],
            cwd=self.root / "world_model_builder",
            env={"PYTHONPATH": build_pythonpath(self.root, self.root / "world_model_builder" / "src")},
            stream_logs=True,
            log_prefix="[World Model]",
        )

        if code != 0:
            self.event_bus.publish("log-message", f"World model builder failed with code {code}.")
            return {"success": False, "message": "Python script failed", "logs": stderr.strip()}

        try:
            graph = extract_json_blob(stdout)
        except Exception as exc:
            self.event_bus.publish("log-message", f"Failed to parse world graph output: {exc}")
            return {
                "success": False,
                "message": "Failed to parse graph output",
                "logs": f"{stderr.strip()}\n{exc}".strip(),
            }

        self.event_bus.publish("update-graph", graph)
        self.event_bus.publish("log-message", "World model built successfully. Graph updated.")
        return {"success": True, "graph": graph, "logs": stderr.strip()}

    def export_graph(self) -> dict[str, Any]:
        return {
            "success": True,
            "message": "Graph data is displayed in the 3D visualization.",
        }

    def ingest_data(self) -> dict[str, Any]:
        script_path = self.root / "ingestion" / "main.py"
        if not script_path.exists():
            return {"success": False, "message": "Ingestion script not found."}

        code, stdout, stderr = self._run_command(
            [self.services.get_python_executable(), str(script_path)],
            cwd=self.root / "ingestion",
            env={"PYTHONPATH": build_pythonpath(self.root, self.root / "ingestion")},
            stream_logs=True,
            log_prefix="[Ingestion]",
        )

        if code != 0:
            return {"success": False, "message": "Python script failed", "logs": stderr.strip()}

        return {"success": True, "message": "Data ingestion complete", "logs": stdout.strip()}

    def calculate_risk(self) -> dict[str, Any]:
        try:
            response = httpx.post(
                f"http://{HOST}:{RISK_ENGINE_PORT}/risk/evaluate",
                json={
                    "action_id": "DESKTOP-DEFAULT",
                    "type": "TACTICAL_DEPLOYMENT",
                    "target_node": "B001",
                    "agent_id": "HSARN-DESKTOP",
                },
                timeout=10.0,
            )
            response.raise_for_status()
            return {"success": True, "result": response.json()}
        except Exception as exc:
            return {"success": False, "message": str(exc)}

    def evaluate_risk(self, payload: dict[str, Any]) -> dict[str, Any]:
        script_path = self.root / "hsarn" / "risk_assessment_engine" / "scripts" / "run_evaluator.py"
        code, stdout, stderr = self._run_command(
            [self.services.get_python_executable(), str(script_path), json.dumps(payload)],
            cwd=self.root,
            env={"PYTHONPATH": build_pythonpath(self.root)},
        )

        if code != 0 and not stdout.strip():
            return {
                "success": False,
                "message": "Risk evaluator failed",
                "logs": stderr.strip(),
            }

        try:
            return extract_json_blob(stdout)
        except Exception as exc:
            return {
                "success": False,
                "message": f"Parse error: {exc}",
                "logs": stdout.strip(),
            }

    def get_autonomy_policy(self) -> dict[str, Any]:
        policy_path = self.root / "hsarn" / "risk_assessment_engine" / "config" / "policies" / "default_policy.yaml"
        policy = load_policy(policy_path)
        return {"success": True, "policy": asdict(policy)}

    def evaluate(self, payload: dict[str, Any]) -> dict[str, Any]:
        cli_args = ["-m", "src.cli", "evaluate", "--disaster", payload["disaster"]]

        if payload.get("risk") is not None and payload.get("confidence") is not None:
            cli_args.extend(["--risk", str(payload["risk"]), "--confidence", str(payload["confidence"])])
        elif payload.get("modelPath") and payload.get("inputJson"):
            cli_args.extend(
                [
                    "--model-path",
                    payload["modelPath"],
                    "--input-json",
                    payload["inputJson"],
                    "--device",
                    payload.get("device", "cpu"),
                ]
            )

        autonomy_root = self.root / "aa_autonomy"
        code, stdout, stderr = self._run_command(
            [self.services.get_python_executable(), *cli_args],
            cwd=autonomy_root,
            env={"PYTHONPATH": build_pythonpath(self.root, autonomy_root)},
        )

        if code != 0:
            raise RuntimeError(stderr.strip() or "Autonomy evaluator failed.")

        return extract_json_blob(stdout)

    def _run_command(
        self,
        args: list[str],
        cwd: Path,
        env: Optional[dict[str, str]] = None,
        stream_logs: bool = False,
        log_prefix: str = "",
    ) -> tuple[int, str, str]:
        merged_env = os.environ.copy()
        merged_env.update({key: str(value) for key, value in (env or {}).items()})

        process = subprocess.Popen(
            args,
            cwd=str(cwd),
            env=merged_env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            errors="replace",
            bufsize=1,
        )

        stdout_lines: list[str] = []
        stderr_lines: list[str] = []

        def consume(stream: Optional[Iterable[str]], collector: list[str], publish: bool) -> None:
            if stream is None:
                return
            for line in stream:
                collector.append(line)
                if publish:
                    message = line.strip()
                    if message:
                        prefix = f"{log_prefix} " if log_prefix else ""
                        self.event_bus.publish("log-message", f"{prefix}{message}")

        stdout_thread = threading.Thread(
            target=consume,
            args=(process.stdout, stdout_lines, False),
            daemon=True,
        )
        stderr_thread = threading.Thread(
            target=consume,
            args=(process.stderr, stderr_lines, stream_logs),
            daemon=True,
        )
        stdout_thread.start()
        stderr_thread.start()

        return_code = process.wait()
        stdout_thread.join()
        stderr_thread.join()
        return return_code, "".join(stdout_lines), "".join(stderr_lines)


class DesktopApp:
    def __init__(self) -> None:
        self.root = project_root()
        self.event_bus = DesktopEventBus()
        self.services = BackgroundServiceManager(self.root, self.event_bus)
        self.bridge = DesktopBridge(self.root, self.event_bus, self.services)
        self.app = FastAPI(title="HSARN Local Desktop Host", version="1.0.0")
        self.app.add_middleware(
            CORSMiddleware,
            allow_origins=["*"],
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )
        self.app.include_router(router_v1)
        self._register_routes()

    def _register_routes(self) -> None:
        @self.app.on_event("startup")
        async def startup() -> None:
            self.services.start()

        @self.app.on_event("shutdown")
        async def shutdown() -> None:
            self.services.stop()

        @self.app.get("/desktop-api/bridge.js")
        async def desktop_bridge() -> PlainTextResponse:
            return PlainTextResponse(BRIDGE_JS, media_type="application/javascript")

        @self.app.get("/desktop-api/events")
        async def desktop_events() -> StreamingResponse:
            listener = self.event_bus.subscribe()

            async def event_generator() -> AsyncIterator[str]:
                try:
                    while True:
                        try:
                            message = await asyncio.to_thread(listener.get, True, 0.5)
                        except queue.Empty:
                            yield ": keep-alive\n\n"
                            continue

                        event_name = message["event"]
                        payload = json.dumps(message["payload"])
                        yield f"event: {event_name}\n"
                        yield f"data: {payload}\n\n"
                finally:
                    self.event_bus.unsubscribe(listener)

            return StreamingResponse(event_generator(), media_type="text/event-stream")

        @self.app.post("/desktop-api/submit-sensor-data")
        async def submit_sensor_data(payload: dict[str, Any]) -> dict[str, Any]:
            return await asyncio.to_thread(self.bridge.submit_sensor_data, payload)

        @self.app.post("/desktop-api/build-world-model")
        async def build_world_model() -> dict[str, Any]:
            return await asyncio.to_thread(self.bridge.build_world_model)

        @self.app.post("/desktop-api/ingest-data")
        async def ingest_data() -> dict[str, Any]:
            return await asyncio.to_thread(self.bridge.ingest_data)

        @self.app.post("/desktop-api/calculate-risk")
        async def calculate_risk() -> dict[str, Any]:
            return await asyncio.to_thread(self.bridge.calculate_risk)

        @self.app.post("/desktop-api/evaluate-risk")
        async def evaluate_risk(payload: dict[str, Any]) -> dict[str, Any]:
            return await asyncio.to_thread(self.bridge.evaluate_risk, payload)

        @self.app.post("/desktop-api/get-autonomy-policy")
        async def get_autonomy_policy() -> dict[str, Any]:
            return await asyncio.to_thread(self.bridge.get_autonomy_policy)

        @self.app.post("/desktop-api/export-graph")
        async def export_graph() -> dict[str, Any]:
            return self.bridge.export_graph()

        @self.app.post("/desktop-api/evaluate")
        async def evaluate(payload: dict[str, Any]) -> dict[str, Any]:
            return await asyncio.to_thread(self.bridge.evaluate, payload)

        @self.app.get("/")
        async def root() -> HTMLResponse:
            return self._serve_static("index.html")

        @self.app.get("/{requested_path:path}")
        async def static_files(requested_path: str) -> FileResponse | HTMLResponse:
            return self._serve_static(requested_path)

    def _serve_static(self, requested_path: str) -> FileResponse | HTMLResponse:
        if requested_path.startswith(("desktop-api/", "api/")):
            raise HTTPException(status_code=404, detail="Not found")

        relative_path = requested_path or "index.html"
        resolved = (self.root / relative_path).resolve()
        root_resolved = self.root.resolve()

        if not str(resolved).startswith(str(root_resolved)):
            raise HTTPException(status_code=403, detail="Forbidden")

        if resolved.is_dir():
            resolved = resolved / "index.html"

        if not resolved.exists() or not resolved.is_file():
            raise HTTPException(status_code=404, detail=f"File not found: {relative_path}")

        if resolved.suffix.lower() == ".html":
            html = resolved.read_text(encoding="utf-8", errors="replace")
            return HTMLResponse(self._inject_bridge(html))

        media_type, _ = mimetypes.guess_type(resolved.name)
        return FileResponse(resolved, media_type=media_type)

    @staticmethod
    def _inject_bridge(html: str) -> str:
        if "/desktop-api/bridge.js" in html:
            return html
        if "</head>" in html:
            return html.replace("</head>", f"    {BRIDGE_TAG}\n</head>", 1)
        return html + BRIDGE_TAG

    def run_server_only(self) -> None:
        uvicorn.run(self.app, host=HOST, port=PORT, log_level="info")

    def run_windowed(self) -> None:
        try:
            import webview
        except ImportError as exc:
            raise RuntimeError(
                "pywebview is not installed. Install dependencies from requirements.txt first."
            ) from exc

        config = uvicorn.Config(self.app, host=HOST, port=PORT, log_level="info")
        server = uvicorn.Server(config)
        server_thread = threading.Thread(target=server.run, daemon=True)
        server_thread.start()

        if not wait_for_port(HOST, PORT, timeout=15.0):
            raise RuntimeError("Local desktop host failed to start on port 8000.")

        try:
            webview.create_window(
                "HSARN Command Center",
                f"http://{HOST}:{PORT}/",
                width=1400,
                height=900,
            )
            webview.start(debug=False)
        finally:
            server.should_exit = True
            server_thread.join(timeout=10)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the lightweight HSARN local desktop app.")
    parser.add_argument(
        "--server-only",
        action="store_true",
        help="Run only the local web host without opening the desktop window.",
    )
    args = parser.parse_args()

    app = DesktopApp()
    if args.server_only:
        app.run_server_only()
    else:
        app.run_windowed()


if __name__ == "__main__":
    main()
