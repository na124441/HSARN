# ingestion/hsarn/cli/commands/dashboard.py

"""
Emergency dashboard for HSARN – mission-control style interface.

Invocation:
    hsarn dashboard run
"""

from __future__ import annotations

import typer
import asyncio
from typing import Dict, Any, List
from datetime import datetime

from rich.console import Console
from rich.layout import Layout
from rich.live import Live
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich import box
from rich.style import Style
from rich.align import Align

from hsarn_inputv1.ingestion.core.services.dashboard_service import DashboardService
from hsarn_inputv1.ingestion.cli.config import get_config
from hsarn_inputv1.ingestion.cli.logger import get_logger

app = typer.Typer(help="Live emergency dashboard")

console = Console()
log = get_logger(__name__)

# ----------------------------------------------------------------------
# Helpers to render colorful panels
# ----------------------------------------------------------------------
def _render_header(timestamp: str) -> Panel:
    blink = Style(blink=True, color="red")
    title = Text("🚨 HSARN EMERGENCY DASHBOARD", style="bold white on red")
    time_text = Text(f"🕒 {timestamp}", style="bold yellow")
    combined = Text.assemble(title, "\n", time_text)
    return Panel(combined, style="on black", border_style="bright_red")

def _render_health(health: Dict[str, Dict[str, Any]]) -> Panel:
    tbl = Table(box=box.SIMPLE, show_header=False)
    tbl.add_column(justify="left")
    tbl.add_column(justify="right")

    for name, info in health.items():
        status = info.get("status", "UNKNOWN").upper()
        icon = {"OK": "✅", "WARN": "⚠️", "FAIL": "❌", "UNKNOWN": "❓"}.get(status, "❓")
        color = {"OK": "green", "WARN": "yellow", "FAIL": "red", "UNKNOWN": "white"}.get(status, "white")
        detail = info.get("detail", "")
        tbl.add_row(Text(icon, style=color), Text(f"{name.title()}: {detail}", style=color))
    return Panel(tbl, title="📡 SYSTEM HEALTH", border_style="bright_yellow", style="on grey15")

def _render_pipeline(status: Dict[str, int]) -> Panel:
    tbl = Table(box=box.SIMPLE_HEAD, header_style="bold white")
    tbl.add_column("Stage", style="cyan")
    tbl.add_column("Count", style="bold yellow", justify="right")

    for stage, count in status.items():
        tbl.add_row(stage.replace("_", " ").title(), str(count))

    return Panel(tbl, title="⚙️ PIPELINE STATUS", border_style="cyan", style="on grey15")

def _render_sensors(sensors: Dict[str, Any]) -> Panel:
    tbl = Table(box=box.SIMPLE_HEAD, header_style="bold magenta")
    tbl.add_column("ID", style="magenta")
    tbl.add_column("Type", style="green")
    tbl.add_column("Trust", style="yellow")

    for s in sensors["top"]:
        trust = s["trust"]
        icon = "🟢" if trust >= 0.9 else ("🟡" if trust >= 0.75 else "🔴")
        tbl.add_row(s["sensor_id"], s["type"], f"{icon} {trust:.2f}")

    footer = f"Total: {sensors['total']}"
    return Panel(tbl, title="🛰️ TOP SENSORS", subtitle=footer, border_style="magenta", style="on grey15")

def _render_alerts(logs: List[str]) -> Panel:
    """Color-code log lines by severity."""
    content = Text()
    for line in logs:
        if "ERROR" in line:
            content.append(line + "\n", style="bold red")
        elif "WARN" in line:
            content.append(line + "\n", style="bold yellow")
        else:
            content.append(line + "\n", style="dim")
    return Panel(content, title="⚠️ ALERT LOG", border_style="bright_red", style="on grey15")

def _render_footer() -> Panel:
    instructions = Text("Press Q or Ctrl+C to quit", style="dim italic")
    return Panel(instructions, style="on black", border_style="bright_black")

# ----------------------------------------------------------------------
# Dashboard refresh loop
# ----------------------------------------------------------------------
async def _refresh_loop(svc: DashboardService):
    while True:
        # Fetch data
        health = svc.get_system_health()
        pipeline = svc.get_pipeline_status()
        sensors = svc.get_sensor_overview()
        logs = svc.get_recent_logs(10)
        ts = svc.get_timestamp()

        # Build layout
        layout = Layout()
        layout.split_column(
            Layout(name="header", size=4),
            Layout(name="body"),
            Layout(name="footer", size=3),
        )

        layout["header"].update(_render_header(ts))

        layout["body"].split_row(
            Layout(name="left", ratio=2),
            Layout(name="right", ratio=3),
        )

        layout["left"].split(
            Layout(name="health", size=10),
            Layout(name="alerts", ratio=1),
        )

        layout["right"].split(
            Layout(name="pipeline", size=10),
            Layout(name="sensors", ratio=1),
        )

        layout["health"].update(_render_health(health))
        layout["pipeline"].update(_render_pipeline(pipeline))
        layout["sensors"].update(_render_sensors(sensors))
        layout["alerts"].update(_render_alerts(logs))
        layout["footer"].update(_render_footer())

        yield layout
        await asyncio.sleep(1)

# ----------------------------------------------------------------------
# Typer command
# ----------------------------------------------------------------------
@app.command(name="run")
def run_dashboard(ctx: typer.Context):
    try:
        config = get_config(ctx)
        svc = DashboardService(config)

        async def _run():
            async for layout in _refresh_loop(svc):
                with Live(layout, console=console, screen=True, refresh_per_second=4):
                    # Optionally check keyboard input here (advanced)
                    pass

        asyncio.run(_run())
    except KeyboardInterrupt:
        console.print("[bold red]🛑 Dashboard stopped.[/]")
    except Exception as exc:
        log.exception("Dashboard crashed")
        typer.echo(f"[red]🚨 Dashboard error: {exc}[/]")
        raise typer.Exit(code=1)

# Alias for convenience
app.command(name="")(run_dashboard)
