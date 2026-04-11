# ingestion/ingestion/connectors/base_connector.py

from abc import ABC, abstractmethod
from typing import AsyncGenerator, Any

from ..contracts import RawSensorData
from ..logger import get_logger

logger = get_logger(__name__)

class BaseConnector(ABC):
    """
    Abstract base class for all sensor data connectors.

    Subclasses must define:
        - `sensor_type`: str
        - `fetch()`: AsyncGenerator[RawSensorData]

    Optional:
        - `close()`: for cleanup (e.g., disconnect clients)
    """

    sensor_type: str

    @abstractmethod
    async def fetch(self, *args: Any, **kwargs: Any) -> AsyncGenerator[RawSensorData, None]:
        """
        Fetch raw sensor data asynchronously.

        Yields:
            RawSensorData -- one unit of raw sensor input per yield.
        """
        raise NotImplementedError

    async def close(self) -> None:
        """
        Clean up any open connections or background tasks.
        Default implementation is a no-op.
        """
        logger.debug("%s connector close() called", self.sensor_type)
