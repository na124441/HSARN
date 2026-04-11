import json
import os
from datetime import datetime
from typing import Dict, Any

class JsonRecorder:
    def __init__(self, filename: str = "sensor_data.json"):
        # Locate the 'data' folder relative to this script
        current_dir = os.path.dirname(os.path.abspath(__file__))
        # Go up two levels: ingestion/storage -> ingestion -> root
        project_root = os.path.dirname(os.path.dirname(current_dir))
        
        self.data_dir = os.path.join(project_root, "data")
        self.filepath = os.path.join(self.data_dir, filename)
        
        # Ensure data directory exists
        os.makedirs(self.data_dir, exist_ok=True)
        
        # Initialize file if missing
        if not os.path.exists(self.filepath):
            with open(self.filepath, 'w') as f:
                json.dump([], f)

    def save_reading(self, data: Dict[str, Any]):
        try:
            # Add timestamp
            if "timestamp" not in data:
                data["timestamp"] = datetime.now().isoformat()

            # Load existing
            records = []
            if os.path.exists(self.filepath) and os.path.getsize(self.filepath) > 0:
                with open(self.filepath, 'r') as f:
                    records = json.load(f)
            
            records.append(data)
            
            with open(self.filepath, 'w') as f:
                json.dump(records, f, indent=4)
            
            print(f"[JsonRecorder] Success: Saved to {self.filepath}")
            return True
        except Exception as e:
            print(f"[JsonRecorder] Error saving data: {e}")
            return False

recorder = JsonRecorder()