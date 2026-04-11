# ingestion/ingestion/validators/file_validator.py

from typing import List, Tuple
from pathlib import Path

from ..contracts import RawSensorData
from ..logger import get_logger

logger = get_logger(__name__)


class FileValidator:
    """
    Basic file validator that checks file-related properties.

    Validates:
    - File extension matches sensor type
    - File size is within reasonable limits
    - File is not corrupted (basic checks)
    """

    def __init__(self):
        # Expected extensions by sensor type
        self.expected_extensions = {
            "satellite": [".tif", ".tiff", ".jp2"],
            "uav": [".json", ".txt"],
            "seismic": [".csv", ".txt"],
            "iot": [".json", ".csv"],
            "robot": [".json", ".txt"],
            "lidar": [".bin", ".pcd", ".las"],
            "crowd": [".json", ".geojson"]
        }

    async def validate(self, data: RawSensorData) -> Tuple[bool, List[str]]:
        """
        Validate file properties.

        Returns:
            Tuple of (is_valid, error_messages)
        """
        errors = []
        metadata = data.metadata

        # Check file size
        if "file_size_bytes" in metadata:
            file_size = metadata["file_size_bytes"]
            if file_size == 0:
                errors.append("zero_file_size")
            elif file_size > 1000000000:  # 1GB limit
                errors.append("file_too_large")

        # Check filename extension if available
        if "filename" in metadata:
            filename = metadata["filename"]
            expected_exts = self.expected_extensions.get(data.sensor_type, [])
            if expected_exts and not any(filename.lower().endswith(ext) for ext in expected_exts):
                errors.append(f"unexpected_extension_for_{data.sensor_type}")

        # Check for basic corruption markers
        if data.payload and b'\x00\x00\x00\x00' in data.payload[:1000]:
            # Simple corruption check - too many null bytes at start
            errors.append("possible_file_corruption")

        return len(errors) == 0, errors
