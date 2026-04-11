# ingestion/ingestion/connectors/seismic_connector.py

import asyncio
from datetime import datetime, timezone
from pathlib import Path
from typing import AsyncGenerator, Dict, Any

from .base import BaseConnector
from ..contracts import RawSensorData
from ..logger import get_logger

logger = get_logger(__name__)

class SeismicConnector(BaseConnector):
    sensor_type = "seismic"

    def __init__(self, csv_path: Path):
        self.csv_path = csv_path.expanduser().resolve()
        self.position = 0

    async def fetch(self) -> AsyncGenerator[RawSensorData, None]:
        logger.info("SeismicConnector monitoring CSV file: %s", self.csv_path)

        while True:
            try:
                async with open(self.csv_path, "r") as f:
                    await f.seek(self.position)
                    line = await f.readline()
                    if not line:
                        await asyncio.sleep(1)
                        continue

                    parts = line.strip().split(",")
                    keys = ["timestamp", "magnitude", "lat", "lon", "depth_km"]
                    values = parts[:len(keys)]
                    row: Dict[str, Any] = dict(zip(keys, values))

                    try:
                        ts = datetime.fromisoformat(row["timestamp"]).replace(tzinfo=timezone.utc)
                    except Exception:
                        ts = datetime.now(timezone.utc)
                    row["timestamp"] = ts.isoformat()

                    payload = ",".join(values).encode()
                    metadata = {
                        "source": str(self.csv_path),
                        "received_at": datetime.now(timezone.utc).isoformat(),
                    }

                    yield RawSensorData(
                        sensor_type=self.sensor_type,
                        payload=payload,
                        metadata=metadata,
                    )

                    self.position = await f.tell()
            except FileNotFoundError:
                logger.warning("CSV file not yet available – retrying in 2s")
                await asyncio.sleep(2)
            except Exception as exc:
                logger.exception("SeismicConnector error: %s", exc)
                await asyncio.sleep(2)
