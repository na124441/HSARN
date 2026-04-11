# ingestion/hsarn/cli/config.py

import os
from pathlib import Path
from typing import Dict, Any, Optional
import yaml
from hsarn_inputv1.ingestion.cli.helpers.json_io import load_config as load_json_or_yaml

DEFAULT_CONFIG_PATH = Path.home() / ".hsarn" / "config.yml"

class Config:
    """Global configuration for the HSARN CLI."""

    def __init__(self, data: Dict[str, Any]):
        self.data = data

    @classmethod
    def load(cls, path: Optional[Path] = None) -> "Config":
        """
        Load configuration from file or environment.

        :param path: Optional path to config file
        :return: Config instance
        """
        if path is None:
            path = Path(os.getenv("HSARN_CONFIG", DEFAULT_CONFIG_PATH))
        if path.exists():
            data = load_json_or_yaml(path)
        else:
            data = {}
        return cls(data)

    def get(self, key: str, default=None):
        """Get a configuration value."""
        return self.data.get(key, default)

def get_config(ctx: Any) -> Config:
    """Get config from Typer context."""
    return ctx.obj["config"]
