# ingestion/ingestion/validators/schema_validator.py

from typing import List, Tuple
import json

from ..contracts import RawSensorData
from ..logger import get_logger

logger = get_logger(__name__)


class SchemaValidator:
    """
    Basic schema validator that checks JSON structure and required fields.

    Validates:
    - JSON format validity
    - Presence of required fields
    - Basic data type checks
    """

    def __init__(self):
        # Required fields by sensor type
        self.required_fields = {
            "uav": ["drone_id", "gps", "timestamp"],
            "seismic": ["timestamp", "magnitude", "lat", "lon"],
            "iot": ["device_id", "readings", "timestamp"],
            "robot": ["robot_id", "position", "status"],
            "crowd": ["geometry", "properties", "type"]
        }

    async def validate(self, data: RawSensorData) -> Tuple[bool, List[str]]:
        """
        Validate schema compliance.

        Returns:
            Tuple of (is_valid, error_messages)
        """
        errors = []

        # Only validate JSON-based sensors
        json_sensors = ["uav", "seismic", "iot", "robot", "crowd"]
        if data.sensor_type not in json_sensors:
            return True, []

        # Try to parse JSON
        try:
            json_data = json.loads(data.payload.decode('utf-8'))
        except json.JSONDecodeError as e:
            errors.append(f"invalid_json_format: {str(e)}")
            return False, errors

        # Check required fields
        required = self.required_fields.get(data.sensor_type, [])
        missing_fields = [field for field in required if field not in json_data]
        if missing_fields:
            errors.append(f"missing_required_fields: {','.join(missing_fields)}")

        # Basic type checks
        if data.sensor_type == "uav":
            gps = json_data.get("gps", {})
            if not isinstance(gps, dict) or "lat" not in gps or "lon" not in gps:
                errors.append("invalid_gps_structure")

        elif data.sensor_type == "iot":
            readings = json_data.get("readings", {})
            if not isinstance(readings, dict):
                errors.append("readings_must_be_object")

        elif data.sensor_type == "crowd":
            geom_type = json_data.get("type")
            if geom_type != "Feature":
                errors.append("geojson_must_be_feature_type")

        return len(errors) == 0, errors
