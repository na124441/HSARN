"""
Simple sensor management service.
"""
from typing import List, Optional
from ..models.sensor import Sensor, SensorStatus
from ..repositories.sensor_repository import SensorRepository
from ..repositories.sensor_data_repository import SensorDataRepository # Import the new repository
from ..exceptions.sensor_exceptions import SensorNotFoundError, SensorRegistrationError
from ...api.schemas.sensor_schemas import SensorData # Import the new schema
from datetime import datetime


class SensorService:
    """
    Service for managing sensors with minimal functionality.
    """

    def __init__(self, sensor_repository: SensorRepository, sensor_data_repository: SensorDataRepository):
        self.sensor_repository = sensor_repository
        self.sensor_data_repository = sensor_data_repository

    def register_sensor(self, name: str, sensor_type: str) -> Sensor:
        """Register a new sensor."""
        sensor = Sensor(
            name=name,
            type=sensor_type
        )
        return self.sensor_repository.save(sensor)

    def get_sensor(self, sensor_id: str) -> Optional[Sensor]:
        """Get sensor by ID."""
        sensor = self.sensor_repository.get_by_id(sensor_id)
        if not sensor:
            raise SensorNotFoundError(sensor_id)
        return sensor

    def list_sensors(self, status: Optional[SensorStatus] = None) -> List[Sensor]:
        """List all sensors with optional status filter."""
        return self.sensor_repository.list_all(status)

    def update_status(self, sensor_id: str, status: SensorStatus) -> Sensor:
        """Update sensor status."""
        sensor = self.get_sensor(sensor_id)
        sensor.status = status
        return self.sensor_repository.save(sensor)

    def ingest_sensor_data(self, sensor_data: SensorData):
        """
        Ingest new sensor data into the system and persist it.
        """
        if not sensor_data.timestamp:
            sensor_data.timestamp = datetime.utcnow().isoformat() + "Z"
            
        self.sensor_data_repository.save(sensor_data)
        print(f"Ingested sensor data: ID={sensor_data.sensor_id}, Type={sensor_data.sensor_type}, Value={sensor_data.value}, Timestamp={sensor_data.timestamp}")
        return {"message": "Sensor data ingested successfully", "data": sensor_data.dict()}

    def get_all_ingested_data(self) -> List[SensorData]:
        """
        Retrieve all stored sensor data readings.
        """
        return self.sensor_data_repository.get_all_readings()
