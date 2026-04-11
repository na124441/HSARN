# ingestion/hsarn/cli/output/tables.py

from __future__ import annotations

from datetime import datetime
from typing import Iterable, Mapping

from rich.table import Table
from rich import box
from rich.text import Text


def _score_to_icon(score: float) -> str:
    """Convert numerical score to a colored emoji."""
    if score >= 0.9:
        return "🟢"
    elif score >= 0.75:
        return "🟡"
    else:
        return "🔴"


def sensor_table(sensors: Iterable[Mapping[str, object]]) -> Table:
    """Display sensor registry with trust score coloring."""
    tbl = Table(title="🛰️  Sensors", box=box.SIMPLE, header_style="bold cyan")
    tbl.add_column("ID", style="magenta")
    tbl.add_column("Type", style="green")
    tbl.add_column("Trust", style="yellow")
    tbl.add_column("Last Seen", style="dim")

    for s in sensors:
        sid = str(s.get("sensor_id", ""))
        stype = str(s.get("sensor_type", ""))
        trust = float(s.get("trust_score", 0.0))
        icon = _score_to_icon(trust)
        trust_display = f"{icon} {trust:.2f}"
        last = s.get("last_seen")
        if isinstance(last, datetime):
            last = last.isoformat(sep=" ", timespec="seconds")
        else:
            last = str(last)
        tbl.add_row(sid, stype, trust_display, last)

    return tbl


def data_record_table(
    records: Iterable[Mapping[str, object]],
    *,
    show_payload: bool = False,
) -> Table:
    """List data records with optional payload preview."""
    tbl = Table(title="📊  Data Records", box=box.MINIMAL_DOUBLE_HEAD, header_style="bold blue")
    tbl.add_column("Record ID", style="magenta")
    tbl.add_column("Sensor", style="green")
    tbl.add_column("Timestamp", style="dim")
    tbl.add_column("Quality", style="yellow")
    tbl.add_column("Status", style="cyan")
    if show_payload:
        tbl.add_column("Preview", style="white")

    for r in records:
        rid = str(r.get("record_id", ""))
        sid = str(r.get("sensor_id", ""))
        ts = r.get("timestamp")
        if isinstance(ts, datetime):
            ts = ts.isoformat(sep=" ", timespec="seconds")
        else:
            ts = str(ts)
        quality = float(r.get("quality_score", 0.0))
        q_icon = "✅" if quality >= 0.8 else "❌"
        status = str(r.get("status", ""))
        row = [rid, sid, ts, f"{q_icon} {quality:.2f}", status]
        if show_payload:
            payload = r.get("payload", b"")
            if isinstance(payload, bytes):
                preview = payload[:40].hex() + ("…" if len(payload) > 40 else "")
            else:
                preview = str(payload)[:40]
            row.append(preview)
        tbl.add_row(*row)

    return tbl


def file_table(files: Iterable[Mapping[str, object]]) -> Table:
    """Render stored file metadata."""
    tbl = Table(title="🗂️  Stored Files", box=box.SIMPLE_HEAD, header_style="bold green")
    tbl.add_column("URI", style="cyan")
    tbl.add_column("Size", justify="right", style="magenta")
    tbl.add_column("Checksum", style="yellow")
    tbl.add_column("Saved At", style="dim")
    tbl.add_column("Valid", style="green")

    for f in files:
        uri = str(f.get("uri", ""))
        size = int(f.get("size_bytes", 0))
        size_str = f"{size:,} B"
        checksum = str(f.get("checksum", ""))
        saved = f.get("saved_at")
        if isinstance(saved, datetime):
            saved = saved.isoformat(sep=" ", timespec="seconds")
        else:
            saved = str(saved)
        valid = f.get("valid", True)
        valid_icon = "✅" if valid else "❌"
        tbl.add_row(uri, size_str, checksum, saved, valid_icon)

    return tbl


def quality_report_panel(report: Mapping[str, object]) -> Table:
    """Compact view of a single quality report."""
    tbl = Table.grid(padding=(0, 1))
    tbl.title = "🔎  Quality Report"
    tbl.box = box.ROUNDED
    tbl.title_style = "bold cyan"

    overall = float(report.get("overall_score", 0.0))
    data_score = float(report.get("data_quality", {}).get("overall_data_quality", 0.0))
    file_score = float(report.get("file_quality", {}).get("overall_file_quality", 0.0))
    sensor_score = float(report.get("sensor_quality", {}).get("overall_sensor_quality", 0.0))

    def _col(val: float) -> str:
        return "green" if val >= 0.8 else ("yellow" if val >= 0.6 else "red")

    tbl.add_row("Overall", Text(f"{overall:.2f}", style=_col(overall)))
    tbl.add_row("Data rules", Text(f"{data_score:.2f}", style=_col(data_score)))
    tbl.add_row("File rules", Text(f"{file_score:.2f}", style=_col(file_score)))
    tbl.add_row("Sensor rules", Text(f"{sensor_score:.2f}", style=_col(sensor_score)))

    return tbl


def pipeline_status_table(status: Mapping[str, int]) -> Table:
    """Live status table for the ingestion pipeline."""
    tbl = Table(title="⚙️  Pipeline Live Status", box=box.SIMPLE, header_style="bold white")
    tbl.add_column("Stage", style="magenta")
    tbl.add_column("Count", justify="right", style="cyan")

    for stage, count in status.items():
        tbl.add_row(stage.replace("_", " ").title(), str(count))

    return tbl
