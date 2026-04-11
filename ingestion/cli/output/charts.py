# ingestion/hsarn/cli/output/charts.py

from __future__ import annotations

from typing import Mapping, Sequence

from rich.table import Table
from rich import box
from rich.bar import Bar


def quality_trend_chart(
    trend_data: Mapping[str, float],
    title: str = "Quality Trend (last 10 records)",
) -> Table:
    """Simple horizontal bar chart for sensor-type quality scores."""
    tbl = Table(title=title, box=box.SIMPLE_HEAD, show_header=False)
    tbl.add_column("Sensor", style="green")
    tbl.add_column("Score", style="cyan")
    tbl.add_column("Bar", style="magenta")

    for sensor, score in sorted(trend_data.items(), key=lambda i: i[1], reverse=True):
        bar = Bar(size=20, begin=0, end=1, value=score, color="green")
        tbl.add_row(sensor, f"{score:.2f}", bar)

    return tbl


def quality_histogram(
    scores: Sequence[float],
    bins: int = 10,
    title: str = "Quality Score Distribution",
) -> Table:
    """Histogram of quality scores."""
    if not scores:
        return Table(title=title, box=box.SIMPLE)

    min_v, max_v = min(scores), max(scores)
    step = (max_v - min_v) / bins if bins else 1.0
    buckets = [0] * bins
    for s in scores:
        idx = min(int((s - min_v) / step), bins - 1)
        buckets[idx] += 1

    tbl = Table(title=title, box=box.SIMPLE_HEAD, show_header=False)
    tbl.add_column("Range", style="dim")
    tbl.add_column("Count", justify="right")
    tbl.add_column("Bar", style="magenta")

    for i, count in enumerate(buckets):
        low = min_v + i * step
        high = low + step
        range_label = f"{low:.2f}‑{high:.2f}"
        bar = Bar(size=20, begin=0, end=max(buckets), value=count, color="yellow")
        tbl.add_row(range_label, str(count), bar)

    return tbl
