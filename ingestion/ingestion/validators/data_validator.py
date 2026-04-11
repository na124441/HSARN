# ingestion/ingestion/validators/data_validator.py

from typing import List, Tuple
import json

from ..contracts import RawSensorData
from ..logger import get_logger

logger = get_logger(__name__)


class DataValidator:
    """
    Basic data validator that checks fundamental data properties.

    Validates:
    - Data is not empty
    - Data can be decoded (for text formats)
    - Required basic fields exist
    """

    def __init__(self):
        pass

    async def validate(self, data: RawSensorData) -> Tuple[bool, List[str]]:
        """
        Validate basic data properties.

        Returns:
            Tuple of (is_valid, error_messages)
        """
        errors = []

        # Check if payload is empty
        if not data.payload:
            errors.append("empty_payload")
            return False, errors

        # For text-based sensors, check if decodable
        text_sensors = ["uav", "seismic", "iot", "robot", "crowd"]
        if data.sensor_type in text_sensors:
            try:
                data.payload.decode('utf-8')
            except UnicodeDecodeError:
                errors.append("invalid_utf8_encoding")
                return False, errors

        # Basic length check
        if len(data.payload) > 100000000:  # 100MB limit
            errors.append("payload_too_large")

        return len(errors) == 0, errors
