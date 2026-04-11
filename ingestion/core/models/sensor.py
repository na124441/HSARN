"""
Sensor model representing a physical or virtual sensor device.
"""
from datetime import datetime
from typing import Optional, Dict, Any
from pydantic import BaseModel, Field
from .enums import SensorType, SensorStatus
import uuid


class Sensor(BaseModel):
    """
    Represents a sensor in the system.

    Attributes:
        id: Unique identifier for the sensor
        name: Human-readable name
        type: Type of sensor
        location_lat: Latitude coordinate
        location_lon: Longitude coordinate
        description: Description of the sensor
        status: Current operational status
        capabilities: Sensor capabilities (resolution, formats, etc.)
        metadata: Additional metadata about the sensor
        created_at: Timestamp when sensor was registered
        updated_at: Timestamp when sensor was last updated
    """
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    type: SensorType
    location_lat: Optional[float] = Field(None, ge=-90, le=90)
    location_lon: Optional[float] = Field(None, ge=-180, le=180)
    description: Optional[str] = None
    status: SensorStatus = SensorStatus.ACTIVE
    capabilities: Dict[str, Any] = Field(default_factory=dict)
    metadata: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    def update_timestamp(self):
        """Update the last modified timestamp."""
        self.updated_at = datetime.utcnow()

    def is_operational(self) -> bool:
        """Check if sensor is currently operational."""
        return self.status in [SensorStatus.ACTIVE, SensorStatus.MAINTENANCE]

    def get_capability(self, key: str, default=None):
        """Get a specific capability value."""
        return self.capabilities.get(key, default)

    def set_capability(self, key: str, value: Any):
        """Set a capability value."""
        self.capabilities[key] = value
        self.update_timestamp()

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat() + "Z"
        }
