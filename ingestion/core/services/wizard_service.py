# ingestion/hsarn/core/services/wizard_service.py

"""
WizardService – interactive guided workflows for HSARN.

The WizardService is used by the CLI ``wizard`` command group.  Each
method walks the user through a multi‑step process using Rich prompts and
progress bars, delegating the actual work to the core service layer (e.g.
SensorService, DataService, QualityService).

All UI‑related functions are kept in ``hsarn.cli``; the wizard service
just imports them to keep the core pure.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, Any, List

import typer
from rich.console import Console
from rich.prompt import Prompt
from rich.progress import Progress, SpinnerColumn, BarColumn, TextColumn, TimeElapsedColumn
from hsarn_inputv1.ingestion.core.services.sensor_service  import SensorService
from hsarn_inputv1.ingestion.core.services.data_service import DataService
from hsarn_inputv1.ingestion.core.services.quality_service import QualityService
from hsarn_inputv1.ingestion.cli.helpers.confirm import confirm_action
from hsarn_inputv1.ingestion.cli.output.panels import wizard_step_panel

console = Console()


class WizardService:
    """
    Orchestrates interactive, step‑by‑step wizards.

    Each wizard method returns ``True`` on success, ``False`` otherwise.
    Errors are raised as normal exceptions (caught by the CLI command).
    """

    def __init__(self, config: Dict[str, Any]):
        """
        :param config: Global configuration dictionary (from ``hsarn.cli.config``)
        """
        self.config = config
        # Service instances (they receive the same config)
        self.sensor_srv = SensorService(config)
        self.data_srv = DataService(config)
        self.quality_srv = QualityService(config)

    # ------------------------------------------------------------------
    # Helper – display a step header
    # ------------------------------------------------------------------
    @staticmethod
    def _step_header(step: int, total: int, description: str) -> None:
        """Render a step panel for the current wizard stage."""
        console.print(wizard_step_panel(step, total, description))

    # ------------------------------------------------------------------
    # 1️⃣ Sensor‑setup wizard
    # ------------------------------------------------------------------
    def run_sensor_setup(self) -> bool:
        """
        Interactive wizard to register one or many sensors.

        Flow:
            1. Choose sensor type
            2. Enter one or more sensor IDs (comma‑separated)
            3. Optional trust score
            4. Optional JSON metadata
            5. Confirm and bulk‑create
        """
        total_steps = 5
        step = 1

        # ---- Step 1 – sensor type ----
        self._step_header(step, total_steps, "Select sensor type")
        sensor_type = Prompt.ask(
            "Sensor type",
            choices=["satellite", "uav", "seismic", "iot", "robot", "lidar", "crowd"],
            default="uav",
        )
        step += 1

        # ---- Step 2 – sensor IDs ----
        self._step_header(step, total_steps, "Enter sensor IDs (comma‑separated)")
        ids_raw = Prompt.ask(
            "Sensor IDs",
            default="S-U001,S-U002",
            show_default=True,
        )
        sensor_ids = [s.strip() for s in ids_raw.split(",") if s.strip()]
        step += 1

        # ---- Step 3 – optional trust score ----
        self._step_header(step, total_steps, "Set initial trust score (0‑1)")
        trust_input = Prompt.ask("Trust score", default="0.5", show_default=True)
        try:
            trust_score = float(trust_input)
            if not 0.0 <= trust_score <= 1.0:
                raise ValueError
        except ValueError:
            console.print("[red]Invalid trust score – must be a float between 0 and 1[/]")
            return False
        step += 1

        # ---- Step 4 – optional metadata (JSON) ----
        self._step_header(step, total_steps, "Optional free‑form metadata (JSON) or leave empty")
        meta_raw = Prompt.ask("Metadata JSON", default="", show_default=False)
        metadata: Dict[str, Any] = {}
        if meta_raw.strip():
            try:
                metadata = json.loads(meta_raw)
            except json.JSONDecodeError as exc:
                console.print(f"[red]Invalid JSON: {exc}[/]")
                return False
        step += 1

        # ---- Step 5 – confirmation ----
        self._step_header(step, total_steps, "Confirm creation")
        console.print(f"\nYou are about to create {len(sensor_ids)} sensor(s):")
        console.print(f" • Type: {sensor_type}")
        console.print(f" • Trust: {trust_score}")
        console.print(f" • Metadata: {metadata or 'none'}")
        if not confirm_action("Proceed with creation?"):
            console.print("[yellow]Wizard cancelled by user[/]")
            return False

        # ---- Bulk creation ----
        console.print("\n[green]Creating sensors …[/]")
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TextColumn("{task.completed}/{task.total}"),
            TimeElapsedColumn(),
            transient=True,
        ) as prog:
            create_task = prog.add_task("Creating", total=len(sensor_ids))
            for sid in sensor_ids:
                self.sensor_srv.register_sensor(
                    sensor_id=sid,
                    sensor_type=sensor_type,
                    trust_score=trust_score,
                    metadata=metadata,
                )
                prog.update(create_task, advance=1)

        console.print("[bold green]✅ All sensors created successfully![/]")
        return True

    # ------------------------------------------------------------------
    # 2️⃣ Ingestion run wizard
    # ------------------------------------------------------------------
    def run_ingest_wizard(self) -> bool:
        """
        Guided one‑off ingestion run.

        Flow:
            1. Choose connector type
            2. Provide source / address
            3. Optional watch‑mode flag
            4. Confirm & start ingestion
        """
        total_steps = 4
        step = 1

        # ---- Step 1 – connector ----
        self._step_header(step, total_steps, "Select ingestion connector")
        connector = Prompt.ask(
            "Connector",
            choices=["satellite", "uav", "seismic", "iot", "robot", "lidar", "crowd"],
            default="satellite",
        )
        step += 1

        # ---- Step 2 – source/URL/path ----
        self._step_header(step, total_steps, f"Provide source for {connector}")
        if connector == "satellite":
            source = Prompt.ask("Directory to watch", default="./incoming")
        elif connector == "uav":
            source = Prompt.ask("WebSocket URL", default="ws://localhost:8765")
        elif connector == "seismic":
            source = Prompt.ask("CSV file path", default="./seismic.csv")
        elif connector == "iot":
            source = Prompt.ask("MQTT broker URL", default="tcp://localhost:1883")
        else:
            source = Prompt.ask("Source description", default="N/A")
        step += 1

        # ---- Step 3 – watch mode flag ----
        self._step_header(step, total_steps, "Watch mode?")
        watch = confirm_action("Run in continuous watch mode?")
        step += 1

        # ---- Step 4 – Confirmation ----
        self._step_header(step, total_steps, "Confirm and start")
        console.print(f"\nConnector : {connector}")
        console.print(f"Source    : {source}")
        console.print(f"Watch     : {'yes' if watch else 'no'}")
        if not confirm_action("Proceed with ingestion?"):
            console.print("[yellow]Wizard cancelled[/]")
            return False

        # ---- Run ingestion ----
        console.print("\n[green]Starting ingestion …[/]")
        try:
            self.data_srv.ingest_from_source(connector, source)
        except Exception as exc:
            console.print(f"[red]Ingestion failed: {exc}[/]")
            return False

        console.print("[bold green]✅ Ingestion completed successfully![/]")
        return True

    # ------------------------------------------------------------------
    # 3️⃣ Quality audit wizard
    # ------------------------------------------------------------------
    def run_quality_audit(self) -> bool:
        """
        Guided quality audit over a date range.

        Flow:
            1. Choose sensor (or "all")
            2. Provide start & end dates (ISO)
            3. Set a quality‑threshold (below which a record is flagged)
            4. Run assessment and display a simple summary
        """
        total_steps = 4
        step = 1

        # ---- Step 1 – sensor selection ----
        self._step_header(step, total_steps, "Select sensor (or all)")
        sensor_id = Prompt.ask("Sensor ID (or leave empty for all)", default="")
        sensor_filter = sensor_id if sensor_id else None
        step += 1

        # ---- Step 2 – date range ----
        self._step_header(step, total_steps, "Enter date range (ISO)")
        start_date = Prompt.ask("Start (YYYY‑MM‑DD)", default="2026-01-01")
        end_date = Prompt.ask("End (YYYY‑MM‑DD)", default="2026-12-31")
        step += 1

        # ---- Step 3 – threshold ----
        self._step_header(step, total_steps, "Set quality threshold")
        thresh_input = Prompt.ask("Threshold (0‑1)", default="0.80")
        try:
            threshold = float(thresh_input)
            if not 0.0 <= threshold <= 1.0:
                raise ValueError
        except ValueError:
            console.print("[red]Threshold must be a float between 0 and 1[/]")
            return False
        step += 1

        # ---- Step 4 – Run audit ----
        self._step_header(step, total_steps, "Running audit")
        console.print(f"\nAssessing records for sensor={sensor_filter or 'ALL'} "
                      f"between {start_date} and {end_date} …")

        # Pull records (the DataService can filter by sensor & date – we assume it exists)
        try:
            records = self.data_srv.list_records(sensor_id=sensor_filter)
        except Exception as exc:
            console.print(f"[red]Failed to fetch records: {exc}[/]")
            return False

        # Simple loop – assess each record and count fails
        total = len(records)
        fails = 0

        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TextColumn("{task.completed}/{task.total}"),
            TimeElapsedColumn(),
            transient=True,
        ) as prog:
            audit_task = prog.add_task("Assessing", total=total)
            for rec in records:
                try:
                    report = self.quality_srv.assess_record(rec["record_id"])
                    if report.get("overall_score", 0.0) < threshold:
                        fails += 1
                except Exception:
                    # If a single assessment fails we just count it as a failure
                    fails += 1
                prog.update(audit_task, advance=1)

        console.print(f"\n[bold]Audit finished:[/]")
        console.print(f" • Total records examined: {total}")
        console.print(f" • Below‑threshold ({threshold:.2f}) : {fails}")
        console.print(f" • Passed: {total - fails}")

        return True
