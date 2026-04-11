# ingestion/hsarn/cli/output/panels.py

"""
Rich ``Panel`` helpers used by the HSARN CLI.

In addition to the original health / audit / error / wizard panels we now
expose a ``quality_report_panel`` that presents a detailed view of a
``QualityReport`` (overall score + data / file / sensor sub‑scores).
"""

from __future__ import annotations

from typing import Mapping, Any

from rich.panel import Panel
from rich.text import Text
from rich.table import Table
from rich import box

# ----------------------------------------------------------------------
# Helper – turn a 0‑1 score into a coloured emoji
# ----------------------------------------------------------------------
def _score_to_icon(score: float) -> str:
    """Return a coloured emoji (🟢, 🟡, 🔴) based on the numeric score."""
    if score >= 0.9:
        return "🟢"
    if score >= 0.75:
        return "🟡"
    return "🔴"


# ----------------------------------------------------------------------
# Existing panels (unchanged)
# ----------------------------------------------------------------------
def health_panel(components: Mapping[str, Mapping[str, object]]) -> Panel:
    """System health summary panel."""
    tbl = Table.grid(padding=(0, 1))
    tbl.title = "🩺 System Health"
    tbl.box = box.ROUNDED
    tbl.title_style = "bold green"

    for name, info in components.items():
        status = str(info.get("status", "UNKNOWN")).upper()
        detail = str(info.get("detail", ""))
        icon = {"OK": "🟢", "WARN": "🟡", "FAIL": "🔴"}.get(status, "❓")
        line = Text(f"{icon} {name.title():15} – {status}", style="bold")
        if detail:
            line.append(f" ({detail})", style="dim")
        tbl.add_row(line)

    return Panel(tbl, border_style="green", expand=False)


def audit_panel(audit: Mapping[str, object]) -> Panel:
    """Audit report panel."""
    timestamp = audit.get("timestamp", "")
    summary = audit.get("summary", "")
    err_cnt = len(audit.get("errors", []))
    warn_cnt = len(audit.get("warnings", []))

    header = Text(f"📋 Audit – {timestamp}", style="bold cyan")
    body = Text()
    body.append(f"Summary: {summary}\n")
    body.append(f"Errors: {err_cnt}  Warnings: {warn_cnt}\n", style="yellow")

    if err_cnt:
        body.append("\n❗ Errors:\n", style="red bold")
        for e in audit["errors"]:
            body.append(f"  • {e.get('message', str(e))}\n", style="red")

    if warn_cnt:
        body.append("\n⚠️ Warnings:\n", style="yellow bold")
        for w in audit["warnings"]:
            body.append(f"  • {w}\n", style="yellow")

    return Panel(body, title=header, border_style="magenta", expand=False)


def error_panel(exc: Exception) -> Panel:
    """Generic error panel for CLI exception handler."""
    title = Text(f"❌  {exc.__class__.__name__}", style="bold red")
    body = Text(str(exc), style="red")
    return Panel(body, title=title, border_style="red", expand=False)


def wizard_step_panel(step: int, total: int, description: str) -> Panel:
    """Interactive wizard step indicator."""
    header = Text(f"🧙‍♀️  Wizard – Step {step}/{total}", style="bold magenta")
    body = Text(description)
    return Panel(body, title=header, border_style="magenta", expand=False)


# ----------------------------------------------------------------------
# NEW – Quality‑Report panel
# ----------------------------------------------------------------------
def quality_report_panel(report: Mapping[str, Any]) -> Panel:
    """
    Render a detailed ``Panel`` for a ``QualityReport``.

    Expected keys (all optional – missing keys default to ``0.0``):
        - ``overall_score``                     – float 0‑1
        - ``data_quality``   (dict) → ``overall_data_quality``
        - ``file_quality``   (dict) → ``overall_file_quality``
        - ``sensor_quality`` (dict) → ``overall_sensor_quality``
        - ``details``        (dict) – extra info (ignored by this view)

    The panel contains a small ``Table`` with colour‑coded icons
    (🟢 = good, 🟡 = caution, 🔴 = poor) and a border whose colour
    reflects the overall health.

    Returns
    -------
    rich.panel.Panel
        Ready to be printed via ``Console.print``.
    """
    # ------------------------------------------------------------------
    # Pull scores, falling back to 0.0 if a key is missing
    # ------------------------------------------------------------------
    overall   = float(report.get("overall_score", 0.0))
    data_sub  = float(report.get("data_quality",   {}).get("overall_data_quality",   0.0))
    file_sub  = float(report.get("file_quality",   {}).get("overall_file_quality",   0.0))
    sensor_sub = float(report.get("sensor_quality", {}).get("overall_sensor_quality", 0.0))

    # ------------------------------------------------------------------
    # Helper to choose a colour for a numeric value
    # ------------------------------------------------------------------
    def _col(val: float) -> str:
        return "green" if val >= 0.8 else ("yellow" if val >= 0.6 else "red")

    # ------------------------------------------------------------------
    # Build a compact table that will be placed inside the panel
    # ------------------------------------------------------------------
    tbl = Table.grid(padding=(0, 1))
    tbl.title = "🔎  Quality Report"
    tbl.box = box.ROUNDED
    tbl.title_style = "bold cyan"

    # Overall score
    tbl.add_row(
        "Overall",
        Text(f"{_score_to_icon(overall)} {overall:.2f}", style=_col(overall)),
    )
    # Sub‑scores
    tbl.add_row(
        "Data rules",
        Text(f"{_score_to_icon(data_sub)} {data_sub:.2f}", style=_col(data_sub)),
    )
    tbl.add_row(
        "File rules",
        Text(f"{_score_to_icon(file_sub)} {file_sub:.2f}", style=_col(file_sub)),
    )
    tbl.add_row(
        "Sensor rules",
        Text(f"{_score_to_icon(sensor_sub)} {sensor_sub:.2f}", style=_col(sensor_sub)),
    )

    # ------------------------------------------------------------------
    # Border colour mirrors the overall health
    # ------------------------------------------------------------------
    border_colour = _col(overall)

    return Panel(tbl, border_style=border_colour, expand=False)
