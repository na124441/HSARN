# ingestion/ingestion/contracts.py
"""
Shared contracts between the ingestion layer and the core domain layer.

These are imported by both sides:
- Ingestion uses them to define what it produces
- Core uses them to know what to expect
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Any, Mapping, Protocol, Tuple


# ─────────────────────────────────────────────────────────────────────
# 1️⃣  Data Structures Passed Through the Ingestion Pipeline
# ─────────────────────────────────────────────────────────────────────

@dataclass(frozen=True)
class RawSensorData:
    """
    Minimal envelope wrapping raw bytes from a sensor with metadata.

    Produced by Connectors.
    """
    sensor_type: str  # e.g., "satellite", "uav"
    payload: bytes  # raw binary or JSON-encoded payload
    metadata: Mapping[str, Any]  # includes source info, timestamps, etc.


@dataclass(frozen=True)
class ValidatedSensorData:
    """
    Result of validation step.

    Still contains raw payload but now has known-valid structure.
    """
    raw: RawSensorData
    validation_errors: Tuple[str, ...] = ()  # empty if passed


@dataclass(frozen=True)
class ProcessedSensorData:
    """
    Structured representation ready for consumption by the core domain.

    Produced by Processors.
    """
    sensor_type: str
    data: Mapping[str, Any]  # normalized dictionary of fields
    metadata: Mapping[str, Any]  # original metadata preserved


@dataclass(frozen=True)
class QualityReport:
    """
    Data quality scores computed during the quality assessment phase.
    """
    quality_score: float  # overall score [0.0 - 1.0]
    confidence_score: float  # human-readable %
    priority_score: int  # integer ranking (e.g. 0–10)
    details: Mapping[str, Any] | None = None  # optional breakdown


# ─────────────────────────────────────────────────────────────────────
# 2️⃣  Interface Contract Between Ingestion and Core Layers
# ─────────────────────────────────────────────────────────────────────

class IDataIngestionService(Protocol):
    """
    Implemented by the core domain layer.

    Called by the ingestion pipeline when data is fully processed and scored.
    """

    async def ingest(
            self,
            data: ProcessedSensorData,
            quality: QualityReport
    ) -> None:
        ...
