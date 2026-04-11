"""
Quality-related exception classes.
"""
from .base import SensorDataError, ValidationException, OperationError

class QualityAssessmentError(OperationError):
    """Exception during quality assessment."""
    def __init__(self, message: str, data_id: str = None, error_code: str = "QAL-001"):
        details = {"data_id": data_id} if data_id else {}
        super().__init__(
            message,
            operation="quality_assessment",
            error_code=error_code,
            details=details
        )

class QualityMetricError(ValidationException):
    """Exception when quality metric data is invalid."""
    def __init__(self, message: str, metric_type: str = None, error_code: str = "QAL-002"):
        details = {"metric_type": metric_type} if metric_type else {}
        super().__init__(
            message,
            error_code=error_code,
            details=details
        )

class QualityCalibrationError(OperationError):
    """Exception during quality metric calibration."""
    def __init__(self, message: str, metric_type: str = None, error_code: str = "QAL-003"):
        details = {"metric_type": metric_type} if metric_type else {}
        super().__init__(
            message,
            operation="quality_calibration",
            error_code=error_code,
            details=details
        )
