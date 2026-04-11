"""
Sensor repository implementation for managing sensor data.
"""
from typing import List, Optional
from datetime import datetime
import uuid
from .base import BaseRepository
from ..models.sensor import Sensor, SensorStatus


class SensorRepository(BaseRepository):
    """
    Repository for managing sensor data.

    Handles persistence of sensor objects.
    """

    def __init__(self, db_path: str = "data/sensors.json", auto_save: bool = True):
        """
        Initialize the sensor repository.

        Args:
            db_path: Path to the sensor data file
            auto_save: Whether to automatically save changes
        """
        super().__init__(db_path, auto_save)

    def save(self, sensor: Sensor) -> Sensor:
        """
        Save a sensor object.

        Args:
            sensor: Sensor object to save

        Returns:
            The saved sensor object
        """
        if not sensor.id:
            sensor.id = str(uuid.uuid4())

        sensor.updated_at = datetime.utcnow()

        # Convert to dictionary for storage
        sensor_data = sensor.model_dump(mode='json')

        # Save to repository
        self._data[sensor.id] = sensor_data

        if self.auto_save:
            self._save_data()

        return sensor

    def get_by_id(self, sensor_id: str) -> Optional[Sensor]:
        """
        Get a sensor by ID.

        Args:
            sensor_id: ID of the sensor to retrieve

        Returns:
            The sensor object if found, None otherwise
        """
        sensor_data = self._data.get(sensor_id)
        if sensor_data:
            return Sensor(**sensor_data)
        return None

    def get_by_name(self, name: str) -> Optional[Sensor]:
        """
        Get a sensor by name.

        Args:
            name: Name of the sensor to find

        Returns:
            The sensor object if found, None otherwise
        """
        for sensor_data in self._data.values():
            if sensor_data['name'] == name:
                return Sensor(**sensor_data)
        return None

    def list_all(self, status: Optional[SensorStatus] = None) -> List[Sensor]:
        """
        List all sensors, optionally filtered by status.

        Args:
            status: Optional status to filter by

        Returns:
            List of sensor objects
        """
        sensors = []
        for sensor_data in self._data.values():
            sensor = Sensor(**sensor_data)
            if status is None or sensor.status == status:
                sensors.append(sensor)
        return sensors

    def list_active(self) -> List[Sensor]:
        """Get all active sensors."""
        return self.list_all(SensorStatus.ACTIVE)

    def update_status(self, sensor_id: str, status: SensorStatus) -> bool:
        """
        Update the status of a sensor.

        Args:
            sensor_id: ID of the sensor to update
            status: New status to set

        Returns:
            True if update was successful, False otherwise
        """
        sensor = self.get_by_id(sensor_id)
        if not sensor:
            return False

        sensor.status = status
        sensor.updated_at = datetime.utcnow()

        # Save back to repository
        self._data[sensor_id] = sensor.model_dump(mode='json')

        if self.auto_save:
            self._save_data()

        return True

    def delete(self, sensor_id: str) -> bool:
        """
        Delete a sensor from the repository.

        Args:
            sensor_id: ID of the sensor to delete

        Returns:
            True if deletion was successful, False otherwise
        """
        if sensor_id in self._data:
            del self._data[sensor_id]
            if self.auto_save:
                self._save_data()
            return True
        return False

    def count_by_type(self, sensor_type: str) -> int:
        """
        Count sensors by type.

        Args:
            sensor_type: Type of sensors to count

        Returns:
            Number of sensors of the specified type
        """
        return sum(1 for s in self.list_all() if s.type.value == sensor_type)

    def get_operational_sensors(self) -> List[Sensor]:
        """
        Get all operational sensors (ACTIVE or MAINTENANCE).

        Returns:
            List of operational sensor objects
        """
        return [s for s in self.list_all() if s.is_operational()]
