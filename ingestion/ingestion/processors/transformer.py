# ingestion/ingestion/processors/transformer.py

import json
from typing import Dict, Any
from datetime import datetime, timezone

from ..contracts import ValidatedSensorData, ProcessedSensorData
from ..logger import get_logger

logger = get_logger(__name__)


class DataTransformer:
    """
    Transforms raw sensor data into structured domain objects.

    Handles:
    - Format conversion (binary → structured)
    - Field mapping and normalization
    - Data enrichment and validation
    - Error handling and fallback strategies
    """

    def __init__(self):
        pass

    async def transform(self, validated_data: ValidatedSensorData) -> ProcessedSensorData:
        """
        Transform validated sensor data into structured domain object.

        Args:
            validated_data: Validated sensor data

        Returns:
            ProcessedSensorData ready for core services
        """
        raw = validated_data.raw
        sensor_type = raw.sensor_type

        # Apply sensor-specific transformation
        if sensor_type == "satellite":
            structured_data = self._transform_satellite(raw)
        elif sensor_type == "uav":
            structured_data = self._transform_uav(raw)
        elif sensor_type == "seismic":
            structured_data = self._transform_seismic(raw)
        elif sensor_type == "iot":
            structured_data = self._transform_iot(raw)
        elif sensor_type == "robot":
            structured_data = self._transform_robot(raw)
        elif sensor_type == "lidar":
            structured_data = self._transform_lidar(raw)
        elif sensor_type == "crowd":
            structured_data = self._transform_crowd(raw)
        else:
            # Generic transformation for unknown types
            structured_data = self._transform_generic(raw)

        return ProcessedSensorData(
            sensor_type=sensor_type,
            data=structured_data,
            metadata=raw.metadata
        )

    def _transform_satellite(self, raw_data) -> Dict[str, Any]:
        """Transform satellite imagery data."""
        # Simulate extraction of bounding box and resolution
        # In practice, you'd use GDAL, rasterio, or similar libraries
        return {
            "bounding_box": [-180, -90, 180, 90],  # Placeholder
            "resolution_meters": 10,  # Placeholder
            "capture_time": self._get_timestamp_from_metadata(raw_data.metadata),
            "cloud_cover_percentage": 0.0,  # Placeholder
            "bands": ["red", "green", "blue", "nir"],  # Common bands
            "format": "GeoTIFF"
        }

    def _transform_uav(self, raw_data) -> Dict[str, Any]:
        """Transform UAV/drone telemetry data."""
        try:
            payload_dict = json.loads(raw_data.payload.decode())

            location = payload_dict.get("gps", {})
            if not location and "location" in payload_dict:
                location = payload_dict["location"]

            return {
                "position": {
                    "latitude": float(location.get("lat", 0)),
                    "longitude": float(location.get("lon", 0)),
                    "altitude": float(payload_dict.get("altitude", 0))
                },
                "orientation": {
                    "heading": float(payload_dict.get("heading", 0)),
                    "pitch": float(payload_dict.get("pitch", 0)),
                    "roll": float(payload_dict.get("roll", 0))
                },
                "battery_level": float(payload_dict.get("battery", 100)),
                "flight_mode": payload_dict.get("mode", "manual"),
                "recorded_at": self._get_timestamp_from_metadata(raw_data.metadata)
            }
        except Exception as e:
            logger.warning(f"UAV transformation failed: {e}")
            return {"error": f"Transformation failed: {str(e)}"}

    def _transform_seismic(self, raw_data) -> Dict[str, Any]:
        """Transform seismic sensor data."""
        try:
            # Parse CSV-like data
            text_content = raw_data.payload.decode('utf-8')
            lines = text_content.strip().split('\n')

            if len(lines) > 1:
                # Assume first line is header
                header = lines[0].split(',')
                data_lines = lines[1:]

                events = []
                for line in data_lines:
                    values = line.split(',')
                    if len(values) >= len(header):
                        event_dict = dict(zip(header, values))
                        events.append({
                            "timestamp": event_dict.get("timestamp", ""),
                            "magnitude": float(event_dict.get("magnitude", 0)),
                            "depth_km": float(event_dict.get("depth_km", 0)),
                            "location": {
                                "latitude": float(event_dict.get("lat", 0)),
                                "longitude": float(event_dict.get("lon", 0))
                            }
                        })

                return {
                    "event_count": len(events),
                    "events": events[:10],  # Limit to first 10 events
                    "time_range": {
                        "start": events[0]["timestamp"] if events else "",
                        "end": events[-1]["timestamp"] if events else ""
                    }
                }
        except Exception as e:
            logger.warning(f"Seismic transformation failed: {e}")

        return {"format": "seismic_csv"}

    def _transform_iot(self, raw_data) -> Dict[str, Any]:
        """Transform IoT sensor data."""
        try:
            payload_dict = json.loads(raw_data.payload.decode())

            readings = payload_dict.get("readings", {})
            location = payload_dict.get("location", {})

            # Convert readings to standardized format
            standardized_readings = {}
            for key, value in readings.items():
                if isinstance(value, (int, float)):
                    standardized_readings[key] = {
                        "value": value,
                        "unit": self._infer_unit(key),
                        "timestamp": self._get_timestamp_from_metadata(raw_data.metadata)
                    }

            return {
                "device_id": payload_dict.get("device_id", "unknown"),
                "location": {
                    "latitude": float(location.get("lat", 0)),
                    "longitude": float(location.get("lon", 0))
                },
                "readings": standardized_readings,
                "battery_level": float(payload_dict.get("battery", 100)),
                "status": payload_dict.get("status", "active")
            }
        except Exception as e:
            logger.warning(f"IoT transformation failed: {e}")
            return {"error": f"Transformation failed: {str(e)}"}

    def _transform_robot(self, raw_data) -> Dict[str, Any]:
        """Transform robotics sensor data."""
        try:
            payload_dict = json.loads(raw_data.payload.decode())

            return {
                "robot_id": payload_dict.get("robot_id", "unknown"),
                "position": {
                    "x": float(payload_dict.get("x", 0)),
                    "y": float(payload_dict.get("y", 0)),
                    "z": float(payload_dict.get("z", 0))
                },
                "orientation": {
                    "yaw": float(payload_dict.get("yaw", 0)),
                    "pitch": float(payload_dict.get("pitch", 0)),
                    "roll": float(payload_dict.get("roll", 0))
                },
                "battery_level": float(payload_dict.get("battery", 100)),
                "operational_status": payload_dict.get("status", "idle"),
                "sensors_active": payload_dict.get("sensors", [])
            }
        except Exception as e:
            logger.warning(f"Robot transformation failed: {e}")
            return {"error": f"Transformation failed: {str(e)}"}

    def _transform_lidar(self, raw_data) -> Dict[str, Any]:
        """Transform LiDAR point cloud data."""
        # For binary LiDAR data, extract basic statistics
        point_count = len(raw_data.payload) // 16  # Rough estimate for XYZI format

        return {
            "point_count": point_count,
            "estimated_scan_area": "unknown",
            "format": "binary_point_cloud",
            "min_intensity": 0,  # Would extract from actual data
            "max_intensity": 255,  # Would extract from actual data
            "timestamp": self._get_timestamp_from_metadata(raw_data.metadata)
        }

    def _transform_crowd(self, raw_data) -> Dict[str, Any]:
        """Transform crowdsourced mobile reports."""
        try:
            payload_dict = json.loads(raw_data.payload.decode())

            geometry = payload_dict.get("geometry", {})
            properties = payload_dict.get("properties", {})

            coordinates = geometry.get("coordinates", [0, 0])
            if geometry.get("type") == "Point" and len(coordinates) >= 2:
                location = {
                    "latitude": float(coordinates[1]),
                    "longitude": float(coordinates[0])
                }
            else:
                location = {"latitude": 0, "longitude": 0}

            return {
                "report_type": properties.get("type", "general"),
                "description": properties.get("description", ""),
                "location": location,
                "reporter_id": properties.get("reporter", "anonymous"),
                "confidence": float(properties.get("confidence", 0.5)),
                "submitted_at": self._get_timestamp_from_metadata(raw_data.metadata),
                "category": properties.get("category", "uncategorized")
            }
        except Exception as e:
            logger.warning(f"Crowd transformation failed: {e}")
            return {"error": f"Transformation failed: {str(e)}"}

    def _transform_generic(self, raw_data) -> Dict[str, Any]:
        """Generic transformation for unknown sensor types."""
        return {
            "payload_size": len(raw_data.payload),
            "content_preview": raw_data.payload[:100].decode('utf-8', errors='ignore') if raw_data.payload[
                :4].isascii() else "[binary data]",
            "transformation_method": "generic_fallback",
            "timestamp": self._get_timestamp_from_metadata(raw_data.metadata)
        }

    def _get_timestamp_from_metadata(self, metadata: Dict[str, Any]) -> str:
        """Extract timestamp from metadata."""
        timestamp_fields = ['received_at', 'captured_at', 'timestamp', 'created_at']
        for field in timestamp_fields:
            if field in metadata:
                return str(metadata[field])
        return datetime.now(timezone.utc).isoformat()

    def _infer_unit(self, measurement_name: str) -> str:
        """Infer unit based on measurement name."""
        name_lower = measurement_name.lower()
        if 'temp' in name_lower:
            return 'celsius'
        elif 'humid' in name_lower:
            return 'percent'
        elif 'press' in name_lower:
            return 'hpa'
        elif 'speed' in name_lower:
            return 'm/s'
        elif 'distance' in name_lower or 'dist' in name_lower:
            return 'meters'
        else:
            return 'unknown'
