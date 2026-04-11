"""
Enumeration definitions for the sensor data management system.
"""
from enum import Enum

class SensorType(str, Enum):
    """Types of sensors supported by the system."""
    SATELLITE = "satellite"
    UAV = "uav"  # Unmanned Aerial Vehicle
    LIDAR = "lidar"  # Light Detection and Ranging
    SEISMIC = "seismic"
    CROWD = "crowd"  # Crowdsourced reports
    THERMAL = "thermal"
    GAS = "gas"
    ACOUSTIC = "acoustic"

class SensorStatus(str, Enum):
    """Operational status of sensors."""
    ACTIVE = "active"
    INACTIVE = "inactive"
    MAINTENANCE = "maintenance"
    ERROR = "error"
    OFFLINE = "offline"

class DataType(str, Enum):
    """Types of data records."""
    IMAGE = "image"
    POINT_CLOUD = "point_cloud"
    MEASUREMENT = "measurement"
    TEXT = "text"
    VIDEO_FRAME = "video_frame"
    AUDIO = "audio"

class MetricType(str, Enum):
    """Types of quality metrics."""
    FILE_SIZE = "file_size"
    SHARPNESS = "sharpness"
    COMPLETENESS = "completeness"
    TIMELINESS = "timeliness"
    ACCURACY = "accuracy"
    CONSISTENCY = "consistency"

class IngestionMethod(str, Enum):
    """Methods of data ingestion."""
    API = "api"
    UPLOAD = "upload"
    STREAM = "stream"
    BATCH = "batch"
    MANUAL = "manual"
