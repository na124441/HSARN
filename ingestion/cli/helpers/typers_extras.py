# ingestion/hsarn/cli/helpers/typer_extras.py

import re
import typer
from typing import Optional

class SensorID(str):
    """Custom type for validating sensor IDs (e.g., S-U001)."""
    @classmethod
    def __get_validators__(cls):
        yield cls.validate

    @classmethod
    def validate(cls, v: str) -> str:
        if not isinstance(v, str):
            raise TypeError("Sensor ID must be a string")
        if not re.match(r"^S-[A-Z]\d{3}$", v):
            raise ValueError("Invalid sensor ID format (expected S-X000)")
        return v

class RecordID(str):
    """Custom type for validating record IDs (e.g., R-00123)."""
    @classmethod
    def __get_validators__(cls):
        yield cls.validate

    @classmethod
    def validate(cls, v: str) -> str:
        if not isinstance(v, str):
            raise TypeError("Record ID must be a string")
        if not re.match(r"^R-\d{5}$", v):
            raise ValueError("Invalid record ID format (expected R-00000)")
        return v
