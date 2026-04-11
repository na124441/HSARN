"""
Quality metric model for assessing sensor data quality.
"""
from datetime import datetime
from typing import Optional
from uuid import UUID, uuid4
from pydantic import BaseModel, Field
from .enums import MetricType


class QualityMetric(BaseModel):
    """
    Represents a quality metric for sensor data.

    Attributes:
        id: Unique identifier for the metric
        sensor_id: ID of the sensor
        data_record_id: Optional ID of specific data record
        metric_type: Type of quality metric
        timestamp: When the metric was calculated
        metric_value: Numerical value of the metric
        threshold_min: Minimum acceptable value
        threshold_max: Maximum acceptable value
        is_healthy: Whether the metric is within acceptable bounds
        description: Description of what this metric measures
    """
    id: UUID = Field(default_factory=uuid4)
    sensor_id: str
    data_record_id: Optional[UUID] = None
    metric_type: MetricType
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    metric_value: float
    threshold_min: Optional[float] = None
    threshold_max: Optional[float] = None
    is_healthy: Optional[bool] = None
    description: Optional[str] = None

    def evaluate_health(self) -> bool:
        """Evaluate if the metric is healthy based on thresholds."""
        if self.threshold_min is not None and self.metric_value < self.threshold_min:
            return False
        if self.threshold_max is not None and self.metric_value > self.threshold_max:
            return False
        return True

    def update_health_status(self):
        """Update the health status based on current thresholds."""
        self.is_healthy = self.evaluate_health()

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat() + "Z",
            UUID: str
        }
