"""
Base exception classes for the sensor data management system.
"""
from typing import Any


class SensorDataError(Exception):
    """Base exception for all sensor data management errors."""

    def __init__(self, message: str, error_code: str = None, details: dict = None):
        self.message = message
        self.error_code = error_code
        self.details = details or {}
        super().__init__(self._build_message())

    def _build_message(self) -> str:
        """Build the final error message."""
        parts = [self.message]
        if self.error_code:
            parts.append(f"Error code: {self.error_code}")
        return " | ".join(parts)

    def to_dict(self) -> dict:
        """Convert exception to dictionary for API responses."""
        return {
            "error": self.__class__.__name__,
            "message": self.message,
            "error_code": self.error_code,
            "details": self.details
        }


class ValidationException(SensorDataError):
    """Base exception for data validation errors."""

    def __init__(self, message: str, field: str = None, value: Any = None, error_code: str = "VAL-001"):
        details = {"field": field, "value": value} if field or value else {}
        super().__init__(message, error_code, details)


class ConfigurationError(SensorDataError):
    """Error related to system configuration."""

    def __init__(self, message: str, component: str = None, error_code: str = "CFG-001"):
        details = {"component": component} if component else {}
        super().__init__(message, error_code, details)


class OperationError(SensorDataError):
    """Error during a system operation."""

    def __init__(self, message: str, operation: str = None, error_code: str = "OP-001"):
        details = {"operation": operation} if operation else {}
        super().__init__(message, error_code, details)
