"""Resolve IP addresses to MAC via the Windows `arp -a` command."""

import re
import subprocess

from wol.exceptions import ARPResolutionError

# Matches lines like: "  192.168.1.1          aa-bb-cc-dd-ee-ff     dynamic"
_ARP_LINE_RE = re.compile(
    r"^\s*(\d{1,3}(?:\.\d{1,3}){3})\s+([\da-f]{2}(?:-[\da-f]{2}){5})\s+",
    re.IGNORECASE | re.MULTILINE,
)


def parse_arp_output(text: str) -> dict[str, str]:
    """Parse the output of `arp -a` into an {ip: mac} mapping.

    MAC addresses are returned in hyphen-separated lowercase form as
    produced by Windows ARP (e.g. "aa-bb-cc-dd-ee-ff").
    """
    return {m.group(1): m.group(2) for m in _ARP_LINE_RE.finditer(text)}


def resolve_ip(ip: str, *, _arp_runner=None) -> str:
    """Resolve *ip* to a MAC address string via the system ARP table.

    Returns a hyphen-separated MAC (e.g. "aa-bb-cc-dd-ee-ff").

    Raises:
        ARPResolutionError: If the IP is not found in the ARP table.
    """
    runner = _arp_runner or _run_arp
    output = runner()
    table = parse_arp_output(output)

    mac = table.get(ip)
    if mac is None:
        raise ARPResolutionError(
            f"Could not resolve {ip} via ARP. "
            "Make sure the host is on the local network and has been "
            "contacted recently, or specify the MAC address directly."
        )
    return mac


def _run_arp() -> str:
    """Execute `arp -a` and return stdout."""
    try:
        result = subprocess.run(
            ["arp", "-a"],
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
        return result.stdout
    except FileNotFoundError as exc:
        raise ARPResolutionError("arp command not found") from exc
    except subprocess.TimeoutExpired as exc:
        raise ARPResolutionError("arp command timed out") from exc
