# ingestion/ingestion/connectors/lidar_connector.py

import asyncio
from datetime import datetime, timezone
from typing import AsyncGenerator

from .base import BaseConnector
from ..contracts import RawSensorData
from ..logger import get_logger

logger = get_logger(__name__)

class LidarConnector(BaseConnector):
    """
    TCP-based connector for streaming LiDAR point cloud data.

    Assumes incoming binary data chunks representing individual scans or frames.
    Each chunk is treated as one RawSensorData payload.

    Parameters
    ----------
    host: str
        Host address to bind/listen on (default '0.0.0.0').
    port: int
        Port number to listen for LiDAR traffic (default 9001).
    buffer_size: int
        Size of receive buffer per packet/frame (default 65536 bytes).
    """

    sensor_type = "lidar"

    def __init__(self, host: str = "0.0.0.0", port: int = 9001, buffer_size: int = 65536):
        self.host = host
        self.port = port
        self.buffer_size = buffer_size
        self.server = None
        self.clients = set()

    async def fetch(self) -> AsyncGenerator[RawSensorData, None]:
        """
        Listen for incoming TCP connections and yield binary LiDAR data chunks.
        """
        logger.info("LidarConnector starting TCP server on %s:%d", self.host, self.port)

        async def handle_client(reader, writer):
            peer = writer.get_extra_info('peername')
            logger.info("New LiDAR client connected: %s", peer)
            self.clients.add(writer)

            try:
                while True:
                    data = await reader.read(self.buffer_size)
                    if not data:
                        break

                    metadata = {
                        "source_ip": peer[0],
                        "source_port": peer[1],
                        "received_at": datetime.now(timezone.utc).isoformat(),
                        "frame_length": len(data),
                    }

                    logger.debug("Received LiDAR frame of size %d bytes", len(data))
                    yield RawSensorData(
                        sensor_type=self.sensor_type,
                        payload=data,
                        metadata=metadata,
                    )
            except Exception as exc:
                logger.warning("LiDAR client error (%s): %s", peer, exc)
            finally:
                self.clients.discard(writer)
                writer.close()
                await writer.wait_closed()
                logger.info("LiDAR client disconnected: %s", peer)

        self.server = await asyncio.start_server(handle_client, self.host, self.port)
        logger.info("LiDAR TCP server running on %s:%d", self.host, self.port)

        # Keep accepting new clients indefinitely
        async with self.server:
            await self.server.serve_forever()

    async def close(self) -> None:
        """
        Close all active client connections and stop the server.
        """
        if self.server:
            logger.info("Shutting down LiDAR TCP server...")
            self.server.close()
            await self.server.wait_closed()

        for writer in list(self.clients):
            try:
                writer.close()
                await writer.wait_closed()
            except Exception:
                pass

        logger.info("LidarConnector shut down")
