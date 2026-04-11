"""
Data record model representing a single sensor data observation.
"""
from datetime import datetime
from typing import Optional, Dict, Any
from uuid import UUID, uuid4
from pydantic import BaseModel, Field, validator
from .enums import DataType, IngestionMethod


class DataRecord(BaseModel):
    """
    Represents a single data record from a sensor.

    Attributes:
        id: Unique identifier for the record
        sensor_id: ID of the sensor that produced this data
        timestamp: When the data was captured
        data_type: Type of data contained
        file_path: Path to the stored data file
        file_format: Format of the data file
        file_size: Size of the data file in bytes
        quality_score: Quality assessment score (0.0 to 1.0)
        metadata: Additional metadata about the data
        ingestion_method: How the data was ingested
        created_at: When the record was created in the system
    """
    id: UUID = Field(default_factory=uuid4)
    sensor_id: str
    timestamp: datetime
    data_type: DataType
    file_path: str
    file_format: str
    file_size: int = Field(ge=0)
    quality_score: float = Field(ge=0.0, le=1.0, default=0.0)
    metadata: Dict[str, Any] = Field(default_factory=dict)
    ingestion_method: IngestionMethod
    created_at: datetime = Field(default_factory=datetime.utcnow)

    @validator('quality_score')
    def validate_quality_score(cls, v):
        """Ensure quality score is between 0 and 1."""
        if not 0.0 <= v <= 1.0:
            raise ValueError('Quality score must be between 0.0 and 1.0')
        return round(v, 4)  # Round to 4 decimal places

    @validator('file_size')
    def validate_file_size(cls, v):
        """Ensure file size is non-negative."""
        if v < 0:
            raise ValueError('File size cannot be negative')
        return v

    def is_high_quality(self, threshold: float = 0.8) -> bool:
        """Check if record meets high quality threshold."""
        return self.quality_score >= threshold

    def get_metadata_value(self, key: str, default=None):
        """Get a metadata value safely."""
        return self.metadata.get(key, default)

    def add_metadata(self, key: str, value: Any):
        """Add metadata to the record."""
        self.metadata[key] = value

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat() + "Z",
            UUID: str
        }
