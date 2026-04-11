# ingestion/ingestion/connectors/satellite_connector.py

import asyncio
from datetime import datetime, timezone
from pathlib import Path
from typing import AsyncGenerator

import aiofiles
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler, FileCreatedEvent

from .base import BaseConnector
from ..contracts import RawSensorData
from ..logger import get_logger

logger = get_logger(__name__)

class SatelliteFileHandler(FileSystemEventHandler):
    def __init__(self, queue: asyncio.Queue):
        self.queue = queue

    def on_created(self, event: FileCreatedEvent):
        if event.is_directory:
            return
        if event.src_path.endswith(".tif"):
            logger.debug("Detected new TIF file: %s", event.src_path)
            asyncio.run_coroutine_threadsafe(
                self.queue.put(event.src_path),
                asyncio.get_event_loop()
            )


class SatelliteConnector(BaseConnector):
    sensor_type = "satellite"

    def __init__(self, ingest_dir: Path):
        self.ingest_dir = ingest_dir.expanduser().resolve()
        self.observer = Observer()
        self.queue: asyncio.Queue = asyncio.Queue(maxsize=100)
        handler = SatelliteFileHandler(self.queue)
        self.observer.schedule(handler, str(self.ingest_dir), recursive=False)
        self.observer.start()
        logger.info("SatelliteConnector watching directory: %s", self.ingest_dir)

    async def fetch(self) -> AsyncGenerator[RawSensorData, None]:
        try:
            while True:
                path_str = await self.queue.get()
                file_path = Path(path_str)

                async with aiofiles.open(file_path, "rb") as f:
                    payload = await f.read()

                metadata = {
                    "filename": file_path.name,
                    "source_path": str(file_path),
                    "received_at": datetime.now(timezone.utc).isoformat(),
                    "file_size_bytes": file_path.stat().st_size,
                }

                logger.debug("SatelliteConnector yielding %s", file_path.name)
                yield RawSensorData(
                    sensor_type=self.sensor_type,
                    payload=payload,
                    metadata=metadata,
                )
        except Exception as exc:
            logger.exception("SatelliteConnector error: %s", exc)
        finally:
            self.observer.stop()
            self.observer.join()

    async def close(self) -> None:
        self.observer.stop()
        self.observer.join()
        logger.info("SatelliteConnector stopped observer thread")
