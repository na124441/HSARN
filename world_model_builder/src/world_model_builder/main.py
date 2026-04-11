"""
World Model Data Supplier
This script processes raw sensor data into a structured world model graph 
and prints the result to standard output for use by other applications.
"""

import sys
import logging
import json
import random
from pathlib import Path

# Configure logging to send messages to stderr, which Electron will capture.
logging.basicConfig(stream=sys.stderr, level=logging.INFO, format='[PYTHON] %(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

def build_world_from_data(sensor_data: list) -> dict:
    """
    Processes a list of heterogenous sensor records into a graph structure.
    Handles complex nested structures (like sample_id arrays) and flat UI inputs alike.
    """
    nodes = []
    edges = []
    node_registry = {}

    for record in sensor_data:
        # Determine unique ID
        sensor_id = record.get('sensor_id') or record.get('sample_id') or record.get('id')
        if not sensor_id or sensor_id in node_registry:
            continue

        # Determine semantic node type
        node_type = 'sensor'
        raw_type = str(record.get('sensor_type') or record.get('type') or "").lower()
        
        if 'building' in sensor_id.lower() or 'b0' in sensor_id.lower():
            node_type = 'building'
        elif 'road' in sensor_id.lower():
            node_type = 'road'
        elif 'seismic' in raw_type or 'thermal' in raw_type or 'radiation' in raw_type:
            node_type = 'hazard'
        elif 'seismic' in sensor_id.lower():
            node_type = 'hazard'

        # Extract attributes dynamically (exclude ID to prevent duplication)
        attributes = {}
        for k, v in record.items():
            if k not in ['sensor_id', 'sample_id', 'id']:
                # For complex data types (lists/dicts), we store them as-is or stringify
                attributes[k] = v

        node = {
            'id': sensor_id,
            'type': node_type,
            'x': random.randint(50, 950),
            'y': random.randint(50, 750),
            'attributes': attributes
        }
        nodes.append(node)
        node_registry[sensor_id] = node

    node_list = list(node_registry.values())
    for i in range(len(node_list)):
        for j in range(i + 1, len(node_list)):
            node1 = node_list[i]
            node2 = node_list[j]
            dist = ((node1['x'] - node2['x'])**2 + (node1['y'] - node2['y'])**2)**0.5
            if dist < 350:
                edges.append({'src': {'id': node1['id']}, 'dst': {'id': node2['id']}})

    return {"Nodes": nodes, "Edges": edges}

def main():
    """
    Main function to read data, build the model, and print it to stdout.
    """
    logger.info("Starting world model build process...")
    try:
        # Robust path resolution: find the 'data' directory relative to the project root
        # This works whether run directly or via Electron.
        script_dir = Path(__file__).resolve().parent
        
        # We look for the 'data' directory in the project root (3 levels up from this script)
        project_root = script_dir.parents[2]
        input_path = project_root / 'data' / 'sensor_data.json'
        
        logger.info(f"Targeting sensor telemetry at: {input_path}")
        
        if not input_path.exists():
            logger.error(f"FATAL: Sensor data file not found at {input_path}")
            # Ensure we return a valid but empty JSON structure so the UI doesn't crash
            print(json.dumps({"Nodes": [], "Edges": []}))
            sys.exit(1)

        with input_path.open('r') as f:
            try:
                sensor_data = json.load(f)
            except json.JSONDecodeError as je:
                logger.error(f"FATAL: Malformed JSON in sensor data: {je}")
                print(json.dumps({"Nodes": [], "Edges": []}))
                sys.exit(1)
        
        if not sensor_data:
            logger.warning("Sensor data file is empty. Generating empty model.")
            print(json.dumps({"Nodes": [], "Edges": []}))
            return

        logger.info(f"Successfully loaded {len(sensor_data)} telemetry records.")

        world_graph = build_world_from_data(sensor_data)
        logger.info(f"Model generation complete: {len(world_graph['Nodes'])} tactical nodes, {len(world_graph['Edges'])} proximity links.")

        # FINAL OUTPUT to stdout for Electron capture
        print(json.dumps(world_graph))
        logger.info("World model broadcast to Mission Control.")

    except Exception as e:
        logger.error(f"CRITICAL SYSTEM ERROR during build: {e}", exc_info=True)
        print(json.dumps({"Nodes": [], "Edges": []}))
        sys.exit(1)

if __name__ == "__main__":
    main()
