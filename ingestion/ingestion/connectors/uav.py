# ingestion/ingestion/connectors/uav_connector.py

import asyncio
import json
from datetime import datetime, timezone
from typing import AsyncGenerator, Optional

from .base import BaseConnector
from ..contracts import RawSensorData
from ..logger import get_logger

logger = get_logger(__name__)

class UAVConnector(BaseConnector):
    sensor_type = "uav"

    def __init__(self, ws_url: str, reconnect_delay: float = 5.0):
        self.ws_url = ws_url
        self.reconnect_delay = reconnect_delay
        self._ws: Optional[object] = None  # websockets.WebSocketClientProtocol placeholder

    async def connect(self) -> None:
        import websockets
        self._ws = await websockets.connect(self.ws_url)
        logger.info("Connected to UAV telemetry feed at %s", self.ws_url)

    async def fetch(self) -> AsyncGenerator[RawSensorData, None]:
        while True:
            try:
                if not self._ws:
                    await self.connect()
                assert self._ws is not None

                async for message in self._ws:
                    try:
                        data = json.loads(message)
                    except json.JSONDecodeError:
                        logger.warning("Malformed JSON from UAV stream – skipping")
                        continue

                    payload = message.encode()
                    metadata = {
                        "drone_id": data.get("drone_id"),
                        "received_at": datetime.now(timezone.utc).isoformat(),
                    }

                    yield RawSensorData(
                        sensor_type=self.sensor_type,
                        payload=payload,
                        metadata=metadata,
                    )
            except Exception as exc:
                logger.warning("Connection lost to UAV – reconnecting in %.1fs", self.reconnect_delay)
                logger.exception(exc)
                await asyncio.sleep(self.reconnect_delay)
                self._ws = None

    async def close(self) -> None:
        if self._ws:
            await self._ws.close()
        logger.info("UAVConnector disconnected")
