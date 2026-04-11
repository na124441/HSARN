# ingestion/world_model_builder/utils/logger_config.py
"""Utility for setting up application logging."""

import logging
import sys
from typing import Optional

def setup_logging(level: int = logging.INFO, log_file: Optional[str] = None):
    """
    Configures the root logger with a standard format.

    Args:
        level: The logging level (e.g., logging.DEBUG, logging.INFO).
        log_file: Optional path to a file to log to. If None, logs to stdout.
    """
    formatter = logging.Formatter(
        fmt='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )

    root_logger = logging.getLogger() # Get the root logger
    root_logger.setLevel(level)

    if root_logger.handlers:
        # Clear existing handlers to avoid duplicate logs if setup is called multiple times
        root_logger.handlers.clear()

    if log_file:
        handler = logging.FileHandler(log_file)
    else:
        handler = logging.StreamHandler(sys.stdout)

    handler.setFormatter(formatter)
    root_logger.addHandler(handler)

    # Prevent logs from being passed to handlers of ancestor loggers (avoids duplication)
    # This is often handled by library loggers, but good to be explicit if needed.
    # For example, if you see logs twice, check parent logger propagation.

    logging.info("Logging configured.")

