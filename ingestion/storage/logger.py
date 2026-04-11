# ingestion/storage/logger.py
import logging
import sys
from typing import Optional

_logger: Optional[logging.Logger] = None


def configure_logger(level: int = logging.INFO) -> logging.Logger:
    """Create (or reuse) a module‑wide logger."""
    global _logger
    if _logger is not None:
        return _logger

    _logger = logging.getLogger("hsarn.storage")
    _logger.setLevel(level)

    handler = logging.StreamHandler(sys.stdout)
    formatter = logging.Formatter(
        "%(asctime)s | %(name)s | %(levelname)s | %(message)s"
    )
    handler.setFormatter(formatter)
    _logger.addHandler(handler)

    return _logger


def get_logger(name: str) -> logging.Logger:
    """Convenient shortcut – returns a child logger."""
    if _logger is None:
        configure_logger()
    return _logger.getChild(name)   # type: ignore[attr-defined]
