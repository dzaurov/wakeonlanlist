"""MAC address parsing, validation, and formatting."""

import re

from wol.exceptions import InvalidMACError

# Accepts MACs with colons, hyphens, dots (Cisco), or no separators.
_MAC_PATTERNS = [
    re.compile(r"^([0-9a-f]{2}[:\-]){5}[0-9a-f]{2}$", re.IGNORECASE),
    re.compile(r"^[0-9a-f]{12}$", re.IGNORECASE),
    re.compile(r"^([0-9a-f]{4}\.){2}[0-9a-f]{4}$", re.IGNORECASE),
]


def parse_mac(value: str) -> bytes:
    """Parse a MAC address string into 6 raw bytes.

    Supported formats:
        AA:BB:CC:DD:EE:FF
        AA-BB-CC-DD-EE-FF
        AABB.CCDD.EEFF
        AABBCCDDEEFF

    Raises:
        InvalidMACError: If the string is not a valid MAC address.
    """
    value = value.strip()
    if not any(p.match(value) for p in _MAC_PATTERNS):
        raise InvalidMACError(f"Invalid MAC address: {value!r}")

    hex_str = re.sub(r"[:\-.]", "", value)
    return bytes.fromhex(hex_str)


def format_mac(mac_bytes: bytes) -> str:
    """Format 6 raw bytes as a colon-separated uppercase MAC string."""
    if len(mac_bytes) != 6:
        raise InvalidMACError(
            f"MAC address must be 6 bytes, got {len(mac_bytes)}"
        )
    return ":".join(f"{b:02X}" for b in mac_bytes)


def is_mac(value: str) -> bool:
    """Return True if *value* looks like a MAC address."""
    return any(p.match(value.strip()) for p in _MAC_PATTERNS)
