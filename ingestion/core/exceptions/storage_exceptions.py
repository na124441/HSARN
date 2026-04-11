"""
Storage-related exception classes.
"""
from .base import SensorDataError, ValidationException, OperationError

class StorageError(OperationError):
    """General storage operation error."""
    def __init__(self, message: str, location: str = None, error_code: str = "STR-001"):
        details = {"location": location} if location else {}
        super().__init__(
            message,
            operation="storage",
            error_code=error_code,
            details=details
        )

class FileNotFoundError(StorageError):
    """Exception when a file cannot be found in storage."""
    def __init__(self, path: str, error_code: str = "STR-002"):
        super().__init__(
            f"File not found: {path}",
            location=path,
            error_code=error_code
        )

class StorageQuotaExceeded(StorageError):
    """Exception when storage quota is exceeded."""
    def __init__(self, current_usage: int, quota: int, error_code: str = "STR-003"):
        super().__init__(
            f"Storage quota exceeded: {current_usage} bytes used of {quota} bytes quota",
            error_code=error_code,
            details={
                "current_usage": current_usage,
                "quota": quota,
                "percentage": round((current_usage / quota) * 100, 2)
            }
        )

class StoragePermissionError(StorageError):
    """Exception when storage permissions are insufficient."""
    def __init__(self, path: str, error_code: str = "STR-004"):
        super().__init__(
            f"Insufficient permissions for storage location: {path}",
            location=path,
            error_code=error_code
        )
