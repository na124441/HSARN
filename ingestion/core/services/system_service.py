# ingestion/hsarn/core/services/system_service.py

"""
SystemService – health‑monitor and diagnostics for the HSARN CLI.

The service is deliberately lightweight: it only needs to return a
dictionary that the CLI panels can render.  All heavyweight checks (DB
ping, connector reachability, etc.) are delegated to tiny helper
functions that can be swapped out for real implementations later.
"""

from __future__ import annotations
import shutil
from typing import Dict
from pathlib import Path
import os
import subprocess
import shutil
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, List
from hsarn_inputv1.ingestion.cli.logger import get_logger

logger = get_logger(__name__)

# ----------------------------------------------------------------------
# Helper utilities (stubs – replace with real checks when available)
# ----------------------------------------------------------------------
def _check_connector_health(connector_name: str) -> Dict[str, str]:
    """
    Dummy health check for a connector.

    In a production system you would try to open a socket / file watch,
    and return a status dict.
    """
    # Simulate OK for all connectors; you can randomise or inject failures.
    return {"status": "OK", "detail": f"{connector_name} reachable"}

def _check_sqlite_db(db_path: Path) -> Dict[str, str]:
    """Very small SQLite‑file health check."""
    if not db_path.exists():
        return {"status": "FAIL", "detail": "DB file missing"}
    try:
        # Quick connection test – open‑close only
        import sqlite3
        conn = sqlite3.connect(str(db_path))
        conn.execute("SELECT 1;")
        conn.close()
        return {"status": "OK", "detail": "SQLite reachable"}
    except Exception as exc:
        return {"status": "FAIL", "detail": str(exc)}


def _check_disk_space(path: Path, warning_threshold: float = 0.20) -> Dict[str, str]:
    """
    Return disk‑space health for *path*.

    *warning_threshold* – fraction of free space below which we emit a WARN.
    """
    try:
        # Check if path exists first
        if not path.exists():
            return {
                "status": "ERROR",
                "detail": f"Path does not exist: {path}"
            }

        total, used, free = shutil.disk_usage(str(path))

        # Handle division by zero
        if total == 0:
            return {
                "status": "ERROR",
                "detail": "Unable to determine disk usage"
            }

        free_frac = free / total
        if free_frac < warning_threshold:
            return {"status": "WARN", "detail": f"{free_frac:.0%} free"}
        return {"status": "OK", "detail": f"{free_frac:.0%} free"}

    except FileNotFoundError:
        return {
            "status": "ERROR",
            "detail": f"Path not found: {path}"
        }
    except PermissionError:
        return {
            "status": "ERROR",
            "detail": f"Permission denied accessing: {path}"
        }
    except Exception as e:
        return {
            "status": "ERROR",
            "detail": f"Error checking disk space: {str(e)}"
        }
# ----------------------------------------------------------------------
# SystemService implementation
# ----------------------------------------------------------------------
class SystemService:
    """
    High‑level health‑monitor / diagnostics service.

    The CLI `system` command group calls into this class.
    """

    def __init__(self, config: Dict[str, Any]):
        """
        :param config: Global configuration dictionary (usually created by
                       ``hsarn.cli.config.Config``).
        """
        self.config = config
        # Resolve common paths from config (fallback defaults)
        storage_cfg = config.get("storage", {})
        self.db_path = Path(storage_cfg.get("db_path", "./data/hsarn.db"))
        self.file_root = Path(storage_cfg.get("file_root", "./data/files"))
        self.log_path = Path(config.get("logging", {}).get("log_file", "./hsarn.log"))

    # ------------------------------------------------------------------
    # Public API – health check
    # ------------------------------------------------------------------
    def check_health(self) -> Dict[str, Dict[str, Any]]:
        """
        Run a quick health‑check for all major subsystems.

        Returns a mapping that the ``health_panel`` can render.
        Example structure:

        {
            "connectors": {
                "satellite": {"status": "OK", "detail": "..."},
                "uav":       {"status": "WARN", "detail": "..."},
                ...
            },
            "database": {"status": "OK", "detail": "..."},
            "disk": {"status": "OK", "detail": "..."},
            "log_file": {"status": "OK", "detail": "..."},
        }
        """
        logger.debug("Running system health check")

        # ---- Connectors -------------------------------------------------
        connectors_cfg = self.config.get("connectors", {})
        connectors_status = {
            name: _check_connector_health(name)
            for name in connectors_cfg.keys()
        }

        # ---- Database ---------------------------------------------------
        db_status = _check_sqlite_db(self.db_path)

        # ---- Disk space -------------------------------------------------
        disk_status = _check_disk_space(self.file_root)

        # ---- Log file ---------------------------------------------------
        log_status = {
            "status": "OK" if self.log_path.exists() else "FAIL",
            "detail": f"{self.log_path} exists" if self.log_path.exists() else "Missing"
        }

        return {
            "connectors": connectors_status,
            "database": db_status,
            "disk": disk_status,
            "log_file": log_status,
        }

    # ------------------------------------------------------------------
    # Log‑tail helper
    # ------------------------------------------------------------------
    def tail_logs(self, lines: int = 20) -> List[str]:
        """
        Return the last *lines* lines from the application log file.

        If the log file does not exist, returns an empty list.
        """
        logger.debug(f"Tailing last {lines} lines from {self.log_path}")
        if not self.log_path.is_file():
            logger.warning("Log file not found")
            return []

        # Use a tiny, memory‑efficient read‑from‑end approach
        try:
            with open(self.log_path, "rb") as f:
                # Seek from the end, read blocks backwards until we have enough lines
                f.seek(0, os.SEEK_END)
                buffer = bytearray()
                block_size = 4096
                while len(buffer) < 1024 * lines and f.tell() > 0:
                    # Move backwards by a block
                    seek = max(f.tell() - block_size, 0)
                    f.seek(seek)
                    buffer[:0] = f.read(min(block_size, f.tell()))
                    f.seek(seek)
                # Decode and split lines
                text = buffer.decode(errors="replace")
                all_lines = text.splitlines()
                return all_lines[-lines:]
        except Exception as exc:
            logger.exception("Failed to tail logs")
            return [f"Error reading logs: {exc}"]

    # ------------------------------------------------------------------
    # Config edit helper
    # ------------------------------------------------------------------
    def edit_config(self) -> None:
        """
        Open the user‑visible configuration file in the preferred editor.

        The editor is chosen from the ``$EDITOR`` environment variable.
        If unset, we fall back to ``nano`` (Linux/macOS) or ``notepad`` on
        Windows.
        """
        editor = os.getenv("EDITOR")
        if not editor:
            if os.name == "nt":
                editor = "notepad"
            else:
                editor = "nano"

        # Resolve the path to the config file that the CLI normally loads
        config_path = os.getenv("HSARN_CONFIG", str(Path.home() / ".hsarn" / "config.yml"))
        logger.info(f"Opening config file {config_path} with {editor}")

        try:
            subprocess.run([editor, config_path], check=True)
        except Exception as exc:
            logger.exception("Failed to open editor")
            raise RuntimeError(f"Unable to launch editor {editor}: {exc}")

    # ------------------------------------------------------------------
    # Misc helper – version string (used by the CLI “--version” flag)
    # ------------------------------------------------------------------
    @staticmethod
    def version() -> str:
        """
        Return a short version string.  In a real deployment you would
        probably read this from a generated ``__version__`` attribute.
        """
        # Hard‑coded for this demo – replace with proper importmeta when packaging.
        return "HSARN CLI v1.0.0"
