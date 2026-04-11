"""
Simple Time-Series JSON Database Service
Handles saving sensor readings to a single JSON file.
"""
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List

# The root directory where data files will be stored.
# Use resolve() to ensure we have an absolute path.
DATA_ROOT = (Path(__file__).resolve().parent.parent.parent / "data")

def get_db_path() -> Path:
    """
    Returns the path to the main sensor data file.
    Example: D:/HSARN/hsarn_inputv1/data/sensor_data.json
    """
    return DATA_ROOT / "sensor_data.json"

def save_sensor_reading(reading: Dict[str, Any]) -> bool:
    """
    Saves a single sensor reading to the sensor_data.json file.

    Args:
        reading: A dictionary containing the sensor data. 
                 It should include a timestamp.

    Returns:
        True if save was successful, False otherwise.
    """
    db_path = get_db_path()
    
    # Print for debugging
    print(f"DEBUG: Attempting to save reading to {db_path}")

    # Ensure the data directory exists
    DATA_ROOT.mkdir(parents=True, exist_ok=True)

    try:
        # Read existing data
        if db_path.exists() and db_path.stat().st_size > 0:
            with open(db_path, "r") as f:
                try:
                    all_data = json.load(f)
                    # Ensure it's a list
                    if not isinstance(all_data, list):
                        print(f"WARNING: {db_path} format incorrect (not a list). Resetting.")
                        all_data = []
                except json.JSONDecodeError:
                    print(f"WARNING: {db_path} is corrupted or empty. Starting fresh.")
                    all_data = []
        else:
            all_data = []

        # Add a server-side timestamp for consistency
        reading['timestamp_utc'] = datetime.utcnow().isoformat()
        
        # Append the new reading
        all_data.append(reading)

        # Write the updated list back to the file
        with open(db_path, "w") as f:
            json.dump(all_data, f, indent=2)
            
        print(f"DEBUG: Successfully wrote to {db_path}")
        return True

    except Exception as e:
        print(f"ERROR: Could not write to database at {db_path}. Details: {e}")
        import traceback
        traceback.print_exc()
        return False
