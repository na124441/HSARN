# ingestion/ingestion/quality/rule/data_quality_rules.py

from typing import Dict, Any, List, Tuple
from datetime import datetime, timezone
import json

from ...contracts import ProcessedSensorData
from ...logger import get_logger

logger = get_logger(__name__)


class DataQualityRules:
    """
    Data quality rules that evaluate the content and structure of processed data.

    Rules include:
    - Completeness checks
    - Consistency validation
    - Range/boundary validation
    - Format compliance
    """

    def __init__(self):
        pass

    async def evaluate_completeness(self, data: ProcessedSensorData) -> Dict[str, Any]:
        """
        Evaluate data completeness - percentage of required fields present.

        Returns:
            Dict with completeness score and missing fields list
        """
        processed_data = data.data
        metadata = data.metadata

        # Define required fields per sensor type
        required_fields_map = {
            "satellite": ["bounding_box", "resolution_meters", "capture_time"],
            "uav": ["position", "orientation", "recorded_at"],
            "seismic": ["events", "event_count"],
            "iot": ["device_id", "location", "readings"],
            "robot": ["robot_id", "position", "operational_status"],
            "lidar": ["point_count", "timestamp"],
            "crowd": ["location", "report_type", "submitted_at"]
        }

        sensor_type = data.sensor_type
        required_fields = required_fields_map.get(sensor_type, [])

        if not required_fields:
            # Generic completeness check
            total_fields = len(processed_data)
            present_fields = sum(1 for v in processed_data.values() if v is not None and v != "")
            completeness = present_fields / total_fields if total_fields > 0 else 0
            missing_fields = [k for k, v in processed_data.items() if v is None or v == ""]
        else:
            # Specific completeness check
            total_required = len(required_fields)
            present_fields = sum(
                1 for field in required_fields if field in processed_data and processed_data[field] is not None)
            completeness = present_fields / total_required if total_required > 0 else 0
            missing_fields = [field for field in required_fields if
                              field not in processed_data or processed_data[field] is None]

        return {
            "completeness_score": completeness,
            "missing_fields": missing_fields,
            "total_required": len(required_fields),
            "present_fields": present_fields
        }

    async def evaluate_consistency(self, data: ProcessedSensorData) -> Dict[str, Any]:
        """
        Evaluate data consistency - check for logical inconsistencies.

        Returns:
            Dict with consistency score and issues found
        """
        processed_data = data.data
        issues = []

        # Check coordinate ranges
        if "location" in processed_data:
            location = processed_data["location"]
            if isinstance(location, dict):
                lat = location.get("latitude", 0)
                lon = location.get("longitude", 0)
                if not (-90 <= lat <= 90):
                    issues.append(f"Latitude {lat} out of range [-90, 90]")
                if not (-180 <= lon <= 180):
                    issues.append(f"Longitude {lon} out of range [-180, 180]")

        # Check timestamp consistency
        timestamp_fields = ["recorded_at", "capture_time", "submitted_at", "timestamp"]
        for field in timestamp_fields:
            if field in processed_data:
                try:
                    ts_str = str(processed_data[field])
                    dt = datetime.fromisoformat(ts_str.replace('Z', '+00:00'))
                    # Check if timestamp is reasonable (not too far in past/future)
                    now = datetime.now(timezone.utc)
                    if abs((dt - now).total_seconds()) > 31536000:  # More than 1 year difference
                        issues.append(f"Timestamp {ts_str} seems unrealistic")
                except Exception:
                    issues.append(f"Invalid timestamp format in {field}: {processed_data[field]}")

        # Sensor-specific consistency checks
        if data.sensor_type == "uav":
            battery = processed_data.get("battery_level", 100)
            if not (0 <= battery <= 100):
                issues.append(f"Battery level {battery}% out of range [0, 100]")

        elif data.sensor_type == "iot":
            readings = processed_data.get("readings", {})
            for reading_name, reading_data in readings.items():
                if isinstance(reading_data, dict):
                    value = reading_data.get("value", 0)
                    unit = reading_data.get("unit", "")
                    # Basic range checks based on unit
                    if unit == "celsius" and not (-100 <= value <= 100):
                        issues.append(f"Temperature {value}°C seems unrealistic")
                    elif unit == "percent" and not (0 <= value <= 100):
                        issues.append(f"Percentage {value}% out of range [0, 100]")

        consistency_score = 1.0 - (len(issues) * 0.1)  # Penalize for each issue
        consistency_score = max(0.0, consistency_score)  # Clamp to [0, 1]

        return {
            "consistency_score": consistency_score,
            "issues": issues,
            "issue_count": len(issues)
        }

    async def evaluate_format_compliance(self, data: ProcessedSensorData) -> Dict[str, Any]:
        """
        Evaluate format compliance - check if data follows expected formats.

        Returns:
            Dict with format compliance score and violations
        """
        processed_data = data.data
        violations = []

        # Check numeric fields
        numeric_fields = ["latitude", "longitude", "altitude", "magnitude", "battery_level"]
        for field in numeric_fields:
            if field in processed_data:
                try:
                    float(processed_data[field])
                except (ValueError, TypeError):
                    violations.append(f"{field} should be numeric but is {type(processed_data[field])}")

        # Check string fields for excessive length
        string_fields = ["description", "report_type", "device_id", "robot_id"]
        for field in string_fields:
            if field in processed_data:
                value = processed_data[field]
                if isinstance(value, str) and len(value) > 1000:
                    violations.append(f"{field} is excessively long ({len(value)} chars)")

        # Check array/object structures
        if data.sensor_type == "seismic":
            events = processed_data.get("events", [])
            if not isinstance(events, list):
                violations.append("events should be a list")
            elif len(events) > 1000:
                violations.append(f"Too many events ({len(events)})")

        format_score = 1.0 - (len(violations) * 0.05)  # Light penalty per violation
        format_score = max(0.0, min(1.0, format_score))

        return {
            "format_score": format_score,
            "violations": violations,
            "violation_count": len(violations)
        }

    async def evaluate_all(self, data: ProcessedSensorData) -> Dict[str, Any]:
        """
        Run all data quality evaluations.

        Returns:
            Combined quality metrics
        """
        completeness = await self.evaluate_completeness(data)
        consistency = await self.evaluate_consistency(data)
        format_compliance = await self.evaluate_format_compliance(data)

        # Calculate weighted overall score
        overall_score = (
                0.4 * completeness["completeness_score"] +
                0.4 * consistency["consistency_score"] +
                0.2 * format_compliance["format_score"]
        )

        return {
            "overall_data_quality": overall_score,
            "completeness": completeness,
            "consistency": consistency,
            "format_compliance": format_compliance
        }
