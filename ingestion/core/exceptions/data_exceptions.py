"""
Data-related exception classes.
"""
from .base import SensorDataError, ValidationException, OperationError

class DataRecordNotFoundError(SensorDataError):
    """Exception when a data record cannot be found."""
    def __init__(self, record_id: str, error_code: str = "DAT-001"):
        super().__init__(
            f"Data record not found: {record_id}",
            error_code=error_code,
            details={"record_id": record_id}
        )

class DataValidationError(ValidationException):
    """Exception when data fails validation."""
    def __init__(self, message: str, field: str = None, error_code: str = "DAT-002"):
        super().__init__(
            message,
            field=field,
            error_code=error_code
        )

class DataProcessingError(OperationError):
    """Exception during data processing."""
    def __init__(self, message: str, process: str = None, error_code: str = "DAT-003"):
        super().__init__(
            message,
            operation="data_processing",
            error_code=error_code,
            details={"process": process}
        )

class DataIntegrityError(OperationError):
    """Exception when data integrity is compromised."""
    def __init__(self, message: str, record_id: str = None, error_code: str = "DAT-004"):
        details = {"record_id": record_id} if record_id else {}
        super().__init__(
            message,
            operation="integrity_check",
            error_code=error_code,
            details=details
        )
