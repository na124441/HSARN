# ingestion/ingestion/logger.py
"""
Global logging configuration for the ingestion module.

Usage:
    from ..logger import get_logger
    logger = get_logger(__name__)
    logger.info("Message")
"""

import logging
import sys
from typing import Optional

# Global logger configuration
_logger: Optional[logging.Logger] = None
_handler: Optional[logging.Handler] = None


def configure_logger(
        level: int = logging.INFO,
        format_string: str = "%(asctime)s | %(name)s | %(levelname)s | %(message)s"
) -> logging.Logger:
    """
    Configure and return the global logger instance.

    Args:
        level: Logging level (default: INFO)
        format_string: Log format string

    Returns:
        Configured logger instance
    """
    global _logger, _handler

    if _logger is not None:
        return _logger

    # Create logger
    _logger = logging.getLogger("hsarn.ingestion")
    _logger.setLevel(level)

    # Create console handler
    _handler = logging.StreamHandler(sys.stdout)
    _handler.setLevel(level)

    # Create formatter
    formatter = logging.Formatter(format_string)
    _handler.setFormatter(formatter)

    # Add handler to logger
    _logger.addHandler(_handler)

    return _logger


def get_logger(name: str) -> logging.Logger:
    """
    Get a logger instance with the specified name.

    Args:
        name: Logger name (typically __name__)

    Returns:
        Logger instance
    """
    if _logger is None:
        configure_logger()

    # Return child logger with the specified name
    return _logger.getChild(name)  # type: ignore


# Configure default logger on module import
configure_logger()
