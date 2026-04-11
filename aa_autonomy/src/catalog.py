# src/catalog.py
import json
import yaml
from pathlib import Path
from typing import Dict, Any, List

def load_catalogue(file_path: str) -> Dict[str, List[Dict[str, Any]]]:
    p = Path(file_path)
    if not p.exists():
        raise FileNotFoundError(f"Catalogue not found: {file_path}")

    with p.open("r", encoding="utf-8") as f:
        if p.suffix.lower() == ".json":
            return json.load(f)
        elif p.suffix.lower() in (".yaml", ".yml"):
            return yaml.safe_load(f)
        else:
            raise ValueError("Unsupported file type. Must be .json or .yaml/.yml")
