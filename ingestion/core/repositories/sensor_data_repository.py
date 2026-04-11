import json
import os
from typing import Dict, Any, List, Optional
from datetime import datetime
import uuid
from pathlib import Path

from .base import BaseRepository
from ingestion.api.schemas.sensor_schemas import SensorData

class SensorDataRepository(BaseRepository):
    """
    Repository for storing raw sensor data readings.
    """
    def __init__(self, db_path: str = "data/sensor_data.json", auto_save: bool = True):
        super().__init__(Path(db_path), auto_save)

    def save(self, sensor_reading: SensorData) -> SensorData:
        """
        Save a sensor data reading.
        """
        # Generate a unique ID for the reading if not provided (though SensorData schema doesn't have one)
        # For now, we'll just use a timestamp-based key or append to a list.
        # Let's append to a list for simplicity, as it's a stream of readings.
        
        # Ensure self.data is a list
        if not isinstance(self.data, list):
            self.data = []

        # Add timestamp if not present
        if not sensor_reading.timestamp:
            sensor_reading.timestamp = datetime.utcnow().isoformat() + "Z"

        self.data.append(sensor_reading.dict())

        if self.auto_save:
            self._save_data()
        
        return sensor_reading

    def get_by_id(self, item_id: str) -> Optional[Dict[str, Any]]:
        """
        Not directly applicable for individual sensor readings in a list,
        but required by BaseRepository. Can be implemented if readings get unique IDs.
        For now, return None.
        """
        return None

    def get_all_readings(self) -> List[SensorData]:
        """
        Retrieve all stored sensor data readings.
        """
        if not isinstance(self.data, list):
            return []
        return [SensorData(**item) for item in self.data]

    def _load_data(self):
        """Load the data from the storage"""
        if self.db_path.exists():
            try:
                with open(self.db_path , "r") as f:
                    # Expecting a list of sensor data dictionaries
                    loaded_data = json.load(f)
                    if isinstance(loaded_data, list):
                        self.data = loaded_data
                    else:
                        print(f"Warning: Data in {self.db_path} is not a list. Initializing as empty list.")
                        self.data = []
            except (json.JSONDecodeError, IOError) as e:
                print(f"Warning : Failed to load data from {self.db_path}: {e}")
                self.data = []
        else:
            self.data = [] # Initialize as empty list if file doesn't exist
