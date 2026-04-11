"""
Data repository implementation for managing sensor data records.
"""
from typing import List, Optional, Dict, Any
from datetime import datetime
from uuid import UUID
import uuid
from .base import BaseRepository
from ..models.data_record import DataRecord, DataType
from ..models.enums import IngestionMethod


class DataRepository(BaseRepository):
    """
    Repository for managing sensor data records.

    Handles persistence of data record objects.
    """

    def __init__(self, db_path: str = "data/data_records.json", auto_save: bool = True):
        """
        Initialize the data repository.

        Args:
            db_path: Path to the data records file
            auto_save: Whether to automatically save changes
        """
        super().__init__(db_path, auto_save)

    def save(self, record: DataRecord) -> DataRecord:
        """
        Save a data record.

        Args:
            record: Data record object to save

        Returns:
            The saved data record object
        """
        if not record.id:
            record.id = uuid.uuid4()

        # Convert to dictionary for storage
        record_data = record.model_dump(mode='json')

        # Save to repository
        self._data[str(record.id)] = record_data

        if self.auto_save:
            self._save_data()

        return record

    def get_by_id(self, record_id: UUID) -> Optional[DataRecord]:
        """
        Get a data record by ID.

        Args:
            record_id: ID of the data record to retrieve

        Returns:
            The data record object if found, None otherwise
        """
        record_data = self._data.get(str(record_id))
        if record_data:
            return DataRecord(**record_data)
        return None

    def list_all(self) -> List[DataRecord]:
        """
        List all data records.

        Returns:
            List of data record objects
        """
        return [DataRecord(**data) for data in self._data.values()]

    def list_filtered(
            self,
            sensor_id: Optional[str] = None,
            data_type: Optional[DataType] = None,
            start_time: Optional[datetime] = None,
            end_time: Optional[datetime] = None,
            min_quality: Optional[float] = None,
            max_quality: Optional[float] = None,
            ingestion_method: Optional[IngestionMethod] = None
    ) -> List[DataRecord]:
        """
        List data records with filtering.

        Args:
            sensor_id: Filter by sensor ID
            data_type: Filter by data type
            start_time: Filter by minimum timestamp
            end_time: Filter by maximum timestamp
            min_quality: Filter by minimum quality score
            max_quality: Filter by maximum quality score
            ingestion_method: Filter by ingestion method

        Returns:
            List of filtered data record objects
        """
        records = []
        for record_data in self._data.values():
            try:
                record = DataRecord(**record_data)

                # Apply filters
                if sensor_id and record.sensor_id != sensor_id:
                    continue
                if data_type and record.data_type != data_type:
                    continue
                if start_time and record.timestamp < start_time:
                    continue
                if end_time and record.timestamp > end_time:
                    continue
                if min_quality is not None and record.quality_score < min_quality:
                    continue
                if max_quality is not None and record.quality_score > max_quality:
                    continue
                if ingestion_method and record.ingestion_method != ingestion_method:
                    continue

                records.append(record)
            except Exception:
                # Skip malformed records
                continue

        # Sort by timestamp descending
        return sorted(records, key=lambda x: x.timestamp, reverse=True)

    def get_recent_by_sensor(self, sensor_id: str, limit: int = 10) -> List[DataRecord]:
        """
        Get recent data records for a sensor.

        Args:
            sensor_id: ID of the sensor
            limit: Maximum number of records to return

        Returns:
            List of recent data records
        """
        return self.list_filtered(sensor_id=sensor_id)[:limit]

    def get_by_file_format(self, file_format: str) -> List[DataRecord]:
        """
        Get data records by file format.

        Args:
            file_format: File format to filter by

        Returns:
            List of data records with the specified file format
        """
        return self.list_filtered(
            min_quality=0.0,  # No quality filter
            file_format=file_format.lower()
        )

    def get_high_quality_records(self, min_quality: float = 0.8) -> List[DataRecord]:
        """
        Get high quality data records.

        Args:
            min_quality: Minimum quality score threshold

        Returns:
            List of high quality data records
        """
        return self.list_filtered(min_quality=min_quality)

    def delete(self, record_id: UUID) -> bool:
        """
        Delete a data record from the repository.

        Args:
            record_id: ID of the data record to delete

        Returns:
            True if deletion was successful, False otherwise
        """
        if str(record_id) in self._data:
            del self._data[str(record_id)]
            if self.auto_save:
                self._save_data()
            return True
        return False

    def count_by_sensor(self, sensor_id: str) -> int:
        """
        Count data records by sensor.

        Args:
            sensor_id: ID of the sensor

        Returns:
            Number of data records from the sensor
        """
        return len(self.list_filtered(sensor_id=sensor_id))

    def get_data_statistics(self, sensor_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Get statistics about data records.

        Args:
            sensor_id: Optional sensor ID to filter by

        Returns:
            Dictionary containing data statistics
        """
        records = self.list_filtered(sensor_id=sensor_id)

        if not records:
            return {
                "total_records": 0,
                "total_size_bytes": 0,
                "average_quality": 0.0,
                "data_types": {},
                "time_range": {"start": None, "end": None}
            }

        total_size = sum(record.file_size for record in records)
        avg_quality = sum(record.quality_score for record in records) / len(records)

        # Count data types
        data_types = {}
        for record in records:
            dt = record.data_type.value
            data_types[dt] = data_types.get(dt, 0) + 1

        # Time range
        timestamps = [record.timestamp for record in records]
        time_range = {
            "start": min(timestamps).isoformat() if timestamps else None,
            "end": max(timestamps).isoformat() if timestamps else None
        }

        return {
            "total_records": len(records),
            "total_size_bytes": total_size,
            "average_quality": round(avg_quality, 4),
            "data_types": data_types,
            "time_range": time_range
        }
