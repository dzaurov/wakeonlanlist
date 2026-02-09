"""JSON config file read/write at ~/.wol/config.json."""

import json
from pathlib import Path
from typing import Any

from wol.exceptions import ConfigError

DEFAULT_CONFIG_PATH = Path.home() / ".wol" / "config.json"

_DEFAULT_CONFIG: dict[str, Any] = {
    "aliases": {},
}


def load_config(config_path: Path = DEFAULT_CONFIG_PATH) -> dict[str, Any]:
    """Load the config from *config_path*, returning defaults if missing."""
    if not config_path.exists():
        return json.loads(json.dumps(_DEFAULT_CONFIG))  # deep copy

    try:
        text = config_path.read_text(encoding="utf-8")
        data = json.loads(text)
    except (OSError, json.JSONDecodeError) as exc:
        raise ConfigError(f"Failed to read config {config_path}: {exc}") from exc

    if not isinstance(data, dict):
        raise ConfigError(f"Config must be a JSON object, got {type(data).__name__}")

    # Ensure required keys exist
    data.setdefault("aliases", {})
    return data


def save_config(
    data: dict[str, Any], config_path: Path = DEFAULT_CONFIG_PATH
) -> None:
    """Write *data* as JSON to *config_path*, creating parent dirs as needed."""
    try:
        config_path.parent.mkdir(parents=True, exist_ok=True)
        config_path.write_text(
            json.dumps(data, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
    except OSError as exc:
        raise ConfigError(f"Failed to write config {config_path}: {exc}") from exc
