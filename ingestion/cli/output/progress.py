# ingestion/hsarn/cli/output/progress.py

from __future__ import annotations

from typing import Iterable, Tuple

from rich.progress import Progress, BarColumn, TimeElapsedColumn, TimeRemainingColumn, TextColumn, SpinnerColumn


def generic_progress(
    description: str = "Working…",
    total: int | None = None,
) -> Progress:
    """Generic progress bar with optional total."""
    columns = [
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(bar_width=None),
        TextColumn("{task.completed}/{task.total}"),
        TimeElapsedColumn(),
    ]
    if total is not None:
        columns.append(TimeRemainingColumn())

    return Progress(*columns, transient=True)


def pipeline_progress(
    stages: Iterable[Tuple[str, int]],
) -> Progress:
    """Multi-stage progress bar for pipeline status."""
    progress = Progress(
        SpinnerColumn(),
        TextColumn("[bold blue]{task.fields[stage]}", justify="right"),
        BarColumn(),
        TextColumn("{task.completed}/{task.total}"),
        TimeElapsedColumn(),
        transient=False,
    )
    for name, total in stages:
        progress.add_task(
            description="",
            total=total,
            stage=name,
            start=False,
        )
    return progress
