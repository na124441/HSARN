import sys
import json
import logging
import os

# Ensure the root HSARN directory is in the path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from HCI.backend_hub import HCIBackendHub

# Suppress external logging for clean JSON output
logging.getLogger().setLevel(logging.ERROR)

def main():
    if len(sys.argv) < 2:
        print(json.dumps({"error": "No sensor data provided"}))
        sys.exit(1)
        
    try:
        sensor_payload = json.loads(sys.argv[1])
        hub = HCIBackendHub()
        results = hub.run_full_decision_cycle(sensor_payload)
        # Only print the JSON, so Electron can parse it stdout easily
        print(json.dumps(results))
    except Exception as e:
        print(json.dumps({"error": str(e)}))
        sys.exit(1)

if __name__ == "__main__":
    main()
