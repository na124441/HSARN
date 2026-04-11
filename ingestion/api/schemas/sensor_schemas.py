from pydantic import BaseModel
from typing import Optional

class SensorData(BaseModel):
    sensor_id: str
    sensor_type: str
    value: float
    unit: Optional[str] = None
    timestamp: Optional[str] = None # Will be set by the server if not provided
