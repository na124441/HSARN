# ingestion/world_model_builder/utils/config_loader.py
"""Utility for loading application configuration."""

import os
import yaml
import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)

DEFAULT_CONFIG_PATH = "config/default.yaml"
ENV_CONFIG_PATH_VAR = "WM_CONFIG_PATH"

def load_config(config_path: str = DEFAULT_CONFIG_PATH) -> Dict[str, Any]:
    """
    Loads configuration from a YAML file.

    Args:
        config_path: Path to the primary config file.

    Returns:
        A dictionary containing the configuration.
    """
    config = {}

    # 1. Load default configuration
    if os.path.exists(DEFAULT_CONFIG_PATH):
        try:
            with open(DEFAULT_CONFIG_PATH, 'r') as f:
                config.update(yaml.safe_load(f) or {})
            logger.debug(f"Loaded default config from {DEFAULT_CONFIG_PATH}")
        except Exception as e:
            logger.error(f"Error loading default config from {DEFAULT_CONFIG_PATH}: {e}")
    else:
        logger.warning(f"Default config file {DEFAULT_CONFIG_PATH} not found.")

    # 2. Override with environment-specific configuration if path is provided via env var
    env_config_path = os.environ.get(ENV_CONFIG_PATH_VAR)
    if env_config_path and os.path.exists(env_config_path):
        try:
            with open(env_config_path, 'r') as f:
                env_config = yaml.safe_load(f) or {}
                config.update(env_config)
                logger.info(f"Overridden config with settings from {env_config_path}")
        except Exception as e:
            logger.error(f"Error loading environment config from {env_config_path}: {e}")
    elif env_config_path:
        logger.warning(f"Environment config file specified by {ENV_CONFIG_PATH_VAR} ({env_config_path}) not found.")

    # 3. Override with specific path if provided and different from defaults/env
    if config_path != DEFAULT_CONFIG_PATH and config_path != env_config_path and os.path.exists(config_path):
        try:
            with open(config_path, 'r') as f:
                specific_config = yaml.safe_load(f) or {}
                config.update(specific_config)
                logger.info(f"Overridden config with settings from {config_path}")
        except Exception as e:
            logger.error(f"Error loading specific config from {config_path}: {e}")

    logger.debug(f"Final configuration loaded: {config}")
    return config

