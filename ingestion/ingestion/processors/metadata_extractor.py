# ingestion/ingestion/processors/metadata_extractor.py

from typing import Dict, Any
from datetime import datetime, timezone
import json

from ..contracts import ValidatedSensorData
from ..logger import get_logger

logger = get_logger(__name__)


class MetadataExtractor:
    """
    Extracts and enriches metadata from sensor data.

    Handles:
    - Timestamp normalization
    - Geospatial information extraction
    - Sensor identification
    - Data lineage tracking
    """

    def __init__(self):
        pass

    async def extract_and_enrich(self, validated_data: ValidatedSensorData) -> ValidatedSensorData:
        """
        Extract and enrich metadata from validated sensor data.

        Args:
            validated_data: Input validated data

        Returns:
            Enhanced ValidatedSensorData with enriched metadata
        """
        raw = validated_data.raw
        metadata = dict(raw.metadata)  # Copy existing metadata

        # Normalize timestamps
        metadata = self._normalize_timestamps(metadata)

        # Extract geospatial info
        metadata = self._extract_geospatial_info(raw, metadata)

        # Identify sensor characteristics
        metadata = self._identify_sensor(raw, metadata)

        # Add processing metadata
        metadata['processed_at'] = datetime.now(timezone.utc).isoformat()
        metadata['processing_version'] = '1.0'

        # Create new RawSensorData with enriched metadata
        enriched_raw = raw.__class__(
            sensor_type=raw.sensor_type,
            payload=raw.payload,
            metadata=metadata
        )

        return ValidatedSensorData(
            raw=enriched_raw,
            validation_errors=validated_data.validation_errors
        )

    def _normalize_timestamps(self, metadata: Dict[str, Any]) -> Dict[str, Any]:
        """Normalize timestamp fields to ISO 8601 UTC format."""
        timestamp_fields = ['received_at', 'captured_at', 'timestamp', 'created_at']

        for field in timestamp_fields:
            if field in metadata:
                try:
                    # Attempt to parse and normalize to UTC
                    ts_str = str(metadata[field])
                    if 'T' not in ts_str and ':' in ts_str:
                        # Likely date + time format
                        dt = datetime.fromisoformat(ts_str.replace(' ', 'T'))
                    else:
                        dt = datetime.fromisoformat(ts_str)

                    if dt.tzinfo is None:
                        dt = dt.replace(tzinfo=timezone.utc)

                    metadata[field] = dt.isoformat()
                except Exception:
                    # Keep original if parsing fails
                    logger.debug(f"Could not normalize timestamp {field}: {metadata[field]}")

        return metadata

    def _extract_geospatial_info(self, raw_data, metadata: Dict[str, Any]) -> Dict[str, Any]:
        """Extract geospatial information from payload or metadata."""
        geo_info = {}

        # Check metadata first
        lat_fields = ['latitude', 'lat', ' Latitude']
        lon_fields = ['longitude', 'lon', 'lng', ' Longitude']

        for field in lat_fields:
            if field in metadata:
                geo_info['latitude'] = float(metadata[field])
                break

        for field in lon_fields:
            if field in metadata:
                geo_info['longitude'] = float(metadata[field])
                break

        # If not in metadata, try to extract from payload
        if not geo_info and raw_data.sensor_type in ['uav', 'crowd']:
            try:
                payload_dict = json.loads(raw_data.payload.decode())
                if 'location' in payload_dict:
                    loc = payload_dict['location']
                    if isinstance(loc, dict):
                        if 'lat' in loc and 'lon' in loc:
                            geo_info['latitude'] = float(loc['lat'])
                            geo_info['longitude'] = float(loc['lon'])
                        elif 'latitude' in loc and 'longitude' in loc:
                            geo_info['latitude'] = float(loc['latitude'])
                            geo_info['longitude'] = float(loc['longitude'])
            except Exception:
                logger.debug("Could not extract geospatial info from payload")

        if geo_info:
            metadata['geospatial'] = geo_info

        return metadata

    def _identify_sensor(self, raw_data, metadata: Dict[str, Any]) -> Dict[str, Any]:
        """Identify sensor characteristics and add to metadata."""
        sensor_info = {
            'sensor_type': raw_data.sensor_type,
            'data_format': self._detect_format(raw_data),
            'source_type': self._detect_source_type(raw_data)
        }

        # Add sensor-specific identifiers
        if 'sensor_id' in metadata:
            sensor_info['sensor_id'] = metadata['sensor_id']
        elif raw_data.sensor_type == 'uav' and 'drone_id' in metadata:
            sensor_info['sensor_id'] = metadata['drone_id']
        elif raw_data.sensor_type == 'iot' and 'device_id' in metadata:
            sensor_info['sensor_id'] = metadata['device_id']

        metadata['sensor_characteristics'] = sensor_info
        return metadata

    def _detect_format(self, raw_data) -> str:
        """Detect data format from payload."""
        if raw_data.sensor_type in ['satellite', 'lidar']:
            return 'binary'
        elif raw_data.sensor_type in ['seismic', 'iot', 'crowd']:
            return 'json'
        else:
            return 'unknown'

    def _detect_source_type(self, raw_data) -> str:
        """Detect source type (automated/sensor vs human/crowd)."""
        if raw_data.sensor_type in ['crowd']:
            return 'human'
        elif raw_data.sensor_type in ['satellite', 'uav', 'seismic', 'iot', 'lidar', 'robot']:
            return 'automated'
        else:
            return 'unknown'
