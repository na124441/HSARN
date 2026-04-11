# ingestion/hsarn/cli/helpers/json_io.py

import json
import yaml
from typing import Dict, Any
from pathlib import Path

def load_config(path: Path) -> Dict[str, Any]:
    """
    Load configuration from a JSON or YAML file.

    :param path: Path to config file
    :return: Configuration dictionary
    """
    with open(path, "r", encoding="utf-8") as f:
        if path.suffix in (".yaml", ".yml"):
            return yaml.safe_load(f) or {}
        else:
            return json.load(f)

def save_config(config: Dict[str, Any], path: Path) -> None:
    """
    Save configuration to a JSON or YAML file.

    :param config: Configuration dictionary
    :param path: Path to config file
    """
    with open(path, "w", encoding="utf-8") as f:
        if path.suffix in (".yaml", ".yml"):
            yaml.safe_dump(config, f, default_flow_style=False)
        else:
            json.dump(config, f, indent=2)
