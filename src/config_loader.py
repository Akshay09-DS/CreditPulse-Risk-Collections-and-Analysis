"""Load the shared CreditPulse project configuration."""

from pathlib import Path
from typing import Any

import yaml


def load_config() -> dict[str, Any]:
    """Load unit economics and pipeline settings from the project YAML file."""
    project_root = Path(__file__).resolve().parents[1]
    config_path = project_root / "config" / "unit_economics.yaml"

    with config_path.open(encoding="utf-8") as config_file:
        config = yaml.safe_load(config_file)

    if not isinstance(config, dict):
        raise ValueError(f"Configuration must be a YAML mapping: {config_path}")

    return config