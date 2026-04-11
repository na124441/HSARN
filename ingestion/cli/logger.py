# ingestion/hsarn/cli/logger.py

import logging
import sys
from typing import Optional
from rich.logging import RichHandler

# Global logger instance
_logger: Optional[logging.Logger] = None

def configure_logger(verbose: bool = False) -> logging.Logger:
    """Configure and return the global logger."""
    global _logger
    if _logger is not None:
        return _logger

    level = logging.DEBUG if verbose else logging.INFO
    _logger = logging.getLogger("hsarn.cli")
    _logger.setLevel(level)

    handler = RichHandler(show_time=False, show_path=False)
    handler.setLevel(level)
    _logger.addHandler(handler)

    return _logger

def get_logger(name: str) -> logging.Logger:
    """Get a logger instance."""
    if _logger is None:
        configure_logger()
    return _logger.getChild(name)
