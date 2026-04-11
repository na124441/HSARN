# ingestion/hsarn/cli/validators.py

import re
from datetime import datetime
from typing import Any

def validate_sensor_id(value: str) -> str:
    """Validate sensor ID format."""
    if not re.match(r"^S-[A-Z]\d{3}$", value):
        raise ValueError("Invalid sensor ID format (expected S-X000)")
    return value

def validate_record_id(value: str) -> str:
    """Validate record ID format."""
    if not re.match(r"^R-\d{5}$", value):
        raise ValueError("Invalid record ID format (expected R-00000)")
    return value

def validate_iso_date(value: str) -> datetime:
    """Validate ISO date string."""
    try:
        return datetime.fromisoformat(value)
    except ValueError:
        raise ValueError("Invalid date format (expected ISO 8601)")
