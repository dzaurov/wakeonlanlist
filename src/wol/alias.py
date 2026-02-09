"""Alias CRUD operations over the wol config."""

from pathlib import Path
from typing import Any

from wol.config import DEFAULT_CONFIG_PATH, load_config, save_config
from wol.exceptions import AliasExistsError, AliasNotFoundError
from wol.mac import format_mac, parse_mac


def add_alias(
    name: str,
    mac: str,
    *,
    ip: str | None = None,
    config_path: Path = DEFAULT_CONFIG_PATH,
) -> dict[str, str]:
    """Add a new alias. Returns the stored alias dict.

    Raises:
        AliasExistsError: If *name* is already defined.
        InvalidMACError: If *mac* is not a valid MAC address.
    """
    cfg = load_config(config_path)
    if name in cfg["aliases"]:
        raise AliasExistsError(f"Alias {name!r} already exists")

    mac_bytes = parse_mac(mac)
    entry: dict[str, str] = {"mac": format_mac(mac_bytes)}
    if ip:
        entry["ip"] = ip

    cfg["aliases"][name] = entry
    save_config(cfg, config_path)
    return entry


def remove_alias(
    name: str, *, config_path: Path = DEFAULT_CONFIG_PATH
) -> None:
    """Remove an alias by name.

    Raises:
        AliasNotFoundError: If *name* does not exist.
    """
    cfg = load_config(config_path)
    if name not in cfg["aliases"]:
        raise AliasNotFoundError(f"Alias {name!r} not found")

    del cfg["aliases"][name]
    save_config(cfg, config_path)


def get_alias(
    name: str, *, config_path: Path = DEFAULT_CONFIG_PATH
) -> dict[str, str]:
    """Get an alias entry by name.

    Raises:
        AliasNotFoundError: If *name* does not exist.
    """
    cfg = load_config(config_path)
    entry = cfg["aliases"].get(name)
    if entry is None:
        raise AliasNotFoundError(f"Alias {name!r} not found")
    return entry


def list_aliases(
    *, config_path: Path = DEFAULT_CONFIG_PATH
) -> dict[str, dict[str, str]]:
    """Return all aliases as {name: {mac, ip?}} mapping."""
    cfg = load_config(config_path)
    return cfg["aliases"]
