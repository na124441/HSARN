# ingestion/ingestion/quality/rule/file_quality_rules.py

import hashlib
from typing import Dict, Any
from datetime import datetime, timezone

from ...contracts import ProcessedSensorData
from ...logger import get_logger

logger = get_logger(__name__)


class FileQualityRules:
    """
    File quality rules that evaluate the characteristics of the source files.

    Rules include:
    - File integrity checks
    - Size appropriateness
    - Age/freshness evaluation
    - Format validation
    """

    def __init__(self):
        pass

    async def evaluate_integrity(self, data: ProcessedSensorData) -> Dict[str, Any]:
        """
        Evaluate file integrity using checksums and basic validation.

        Returns:
            Dict with integrity score and validation results
        """
        metadata = data.metadata
        payload = getattr(data, 'raw', None)

        if payload and hasattr(payload, 'payload'):
            # Calculate actual checksum if we have access to raw data
            actual_checksum = hashlib.sha256(payload.payload).hexdigest()
            expected_checksum = metadata.get('payload_sha256', '')

            if expected_checksum and actual_checksum != expected_checksum:
                integrity_issues = ["Checksum mismatch"]
                integrity_score = 0.0
            else:
                integrity_issues = []
                integrity_score = 1.0
        else:
            # No raw data access - rely on metadata
            integrity_score = 0.8  # Conservative score
            integrity_issues = ["No raw data access for full integrity check"]

        return {
            "integrity_score": integrity_score,
            "issues": integrity_issues
        }

    async def evaluate_size_appropriateness(self, data: ProcessedSensorData) -> Dict[str, Any]:
        """
        Evaluate if file size is appropriate for the sensor type.

        Returns:
            Dict with size score and analysis
        """
        metadata = data.metadata
        file_size = metadata.get('file_size_bytes', 0)

        # Expected size ranges by sensor type (in bytes)
        size_ranges = {
            "satellite": (1000000, 1000000000),  # 1MB - 1GB
            "uav": (100, 1000000),  # 100B - 1MB
            "seismic": (100, 100000000),  # 100B - 100MB
            "iot": (10, 10000),  # 10B - 10KB
            "robot": (100, 5000000),  # 100B - 5MB
            "lidar": (1000, 1000000000),  # 1KB - 1GB
            "crowd": (50, 10000)  # 50B - 10KB
        }

        sensor_type = data.sensor_type
        min_size, max_size = size_ranges.get(sensor_type, (1, 1000000000))

        if file_size < min_size:
            size_score = 0.3  # Too small
            size_analysis = "File too small for sensor type"
        elif file_size > max_size:
            size_score = 0.5  # Too large (but might still be valid)
            size_analysis = "File larger than typical for sensor type"
        else:
            size_score = 1.0  # Within expected range
            size_analysis = "File size appropriate"

        return {
            "size_score": size_score,
            "analysis": size_analysis,
            "file_size_bytes": file_size,
            "expected_range": f"{min_size}-{max_size} bytes"
        }

    async def evaluate_freshness(self, data: ProcessedSensorData) -> Dict[str, Any]:
        """
        Evaluate data freshness based on timestamps.

        Returns:
            Dict with freshness score and age information
        """
        metadata = data.metadata

        # Look for timestamp fields
        timestamp_fields = ['received_at', 'captured_at', 'timestamp', 'created_at']
        timestamp = None

        for field in timestamp_fields:
            if field in metadata:
                try:
                    timestamp = datetime.fromisoformat(str(metadata[field]).replace('Z', '+00:00'))
                    break
                except Exception:
                    continue

        if timestamp is None:
            # Try to find timestamp in processed data
            processed_data = data.data
            for field in timestamp_fields:
                if field in processed_data:
                    try:
                        timestamp = datetime.fromisoformat(str(processed_data[field]).replace('Z', '+00:00'))
                        break
                    except Exception:
                        continue

        if timestamp is None:
            freshness_score = 0.5  # Unknown freshness
            age_seconds = None
            freshness_analysis = "No timestamp found for freshness evaluation"
        else:
            age_seconds = (datetime.now(timezone.utc) - timestamp).total_seconds()

            # Score based on age (freshness degrades over time)
            # Within 1 minute: 1.0, within 1 hour: 0.8, within 1 day: 0.6, older: 0.3
            if age_seconds <= 60:
                freshness_score = 1.0
                freshness_analysis = "Very fresh"
            elif age_seconds <= 3600:  # 1 hour
                freshness_score = 0.8
                freshness_analysis = "Fresh"
            elif age_seconds <= 86400:  # 1 day
                freshness_score = 0.6
                freshness_analysis = "Moderately fresh"
            else:
                freshness_score = 0.3
                freshness_analysis = "Stale data"

        return {
            "freshness_score": freshness_score,
            "age_seconds": age_seconds,
            "analysis": freshness_analysis
        }

    async def evaluate_format_validation(self, data: ProcessedSensorData) -> Dict[str, Any]:
        """
        Validate file format based on sensor type expectations.

        Returns:
            Dict with format validation score and findings
        """
        metadata = data.metadata
        sensor_type = data.sensor_type

        expected_formats = {
            "satellite": ["GeoTIFF", "binary"],
            "uav": ["JSON", "text"],
            "seismic": ["CSV", "text"],
            "iot": ["JSON", "text"],
            "robot": ["JSON", "text"],
            "lidar": ["binary", "LAS", "PCD"],
            "crowd": ["GeoJSON", "JSON", "text"]
        }

        content_type = metadata.get('content_type', 'unknown')
        expected_types = expected_formats.get(sensor_type, ['unknown'])

        if content_type in expected_types or content_type == 'unknown':
            format_score = 1.0 if content_type != 'unknown' else 0.7
            format_analysis = f"Format {content_type} acceptable"
        else:
            format_score = 0.4
            format_analysis = f"Format {content_type} unexpected for {sensor_type}"

        return {
            "format_validation_score": format_score,
            "analysis": format_analysis,
            "content_type": content_type,
            "expected_types": expected_types
        }

    async def evaluate_all(self, data: ProcessedSensorData) -> Dict[str, Any]:
        """
        Run all file quality evaluations.

        Returns:
            Combined file quality metrics
        """
        integrity = await self.evaluate_integrity(data)
        size_appropriateness = await self.evaluate_size_appropriateness(data)
        freshness = await self.evaluate_freshness(data)
        format_validation = await self.evaluate_format_validation(data)

        # Calculate weighted overall score
        overall_score = (
                0.3 * integrity["integrity_score"] +
                0.25 * size_appropriateness["size_score"] +
                0.3 * freshness["freshness_score"] +
                0.15 * format_validation["format_validation_score"]
        )

        return {
            "overall_file_quality": overall_score,
            "integrity": integrity,
            "size_appropriateness": size_appropriateness,
            "freshness": freshness,
            "format_validation": format_validation
        }
