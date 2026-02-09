"""Exception hierarchy for wol."""


class WolError(Exception):
    """Base exception for all wol errors."""


class InvalidMACError(WolError):
    """Raised when a MAC address string cannot be parsed."""


class ARPResolutionError(WolError):
    """Raised when an IP address cannot be resolved to a MAC via ARP."""


class AliasNotFoundError(WolError):
    """Raised when a requested alias does not exist in the config."""


class AliasExistsError(WolError):
    """Raised when trying to add an alias that already exists."""


class ConfigError(WolError):
    """Raised on config file read/write failures."""
