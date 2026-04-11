"""
Sensor-related exception classes.
"""
from .base import SensorDataError, ValidationException, OperationError


class SensorNotFoundError(SensorDataError):
    """Exception when a sensor cannot be found."""
    def __init__(self, sensor_id: str, error_code: str = "SNS-001"):
        super().__init__(
            f"Sensor not found: {sensor_id}",
            error_code=error_code,
            details={"sensor_id": sensor_id}
        )

class SensorValidationError(ValidationException):
    """Exception when sensor data fails validation."""
    def __init__(self, message: str, field: str = None, error_code: str = "SNS-002"):
        super().__init__(
            message,
            field=field,
            error_code=error_code
        )

class SensorStatusError(OperationError):
    """Exception related to sensor status operations."""
    def __init__(self, sensor_id: str, message: str, error_code: str = "SNS-003"):
        super().__init__(
            message,
            operation="status_update",
            error_code=error_code,
            details={"sensor_id": sensor_id}
        )

class SensorRegistrationError(OperationError):
    """Exception when sensor registration fails."""
    def __init__(self, message: str, sensor_id: str = None, error_code: str = "SNS-004"):
        details = {"sensor_id": sensor_id} if sensor_id else {}
        super().__init__(
            message,
            operation="registration",
            error_code=error_code,
            details=details
        )
