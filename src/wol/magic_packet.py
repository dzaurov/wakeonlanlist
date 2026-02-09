"""Build and send Wake-on-LAN magic packets over UDP."""

import socket
import time

from wol.mac import parse_mac

MAGIC_HEADER = b"\xff" * 6
DEFAULT_PORT = 9
DEFAULT_BROADCAST = "255.255.255.255"


def build_magic_packet(mac: str | bytes) -> bytes:
    """Build a WoL magic packet: 6x 0xFF + 16x MAC (102 bytes total).

    *mac* may be a string (any accepted format) or 6 raw bytes.
    """
    mac_bytes = parse_mac(mac) if isinstance(mac, str) else mac
    return MAGIC_HEADER + mac_bytes * 16


def send_magic_packet(
    mac: str | bytes,
    *,
    port: int = DEFAULT_PORT,
    broadcast: str = DEFAULT_BROADCAST,
    interface: str = "",
    count: int = 1,
    interval: float = 0.0,
) -> int:
    """Send one or more magic packets via UDP broadcast.

    Returns the number of packets actually sent.
    """
    packet = build_magic_packet(mac)
    sent = 0

    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        if interface:
            sock.bind((interface, 0))

        for i in range(count):
            sock.sendto(packet, (broadcast, port))
            sent += 1
            if interval > 0 and i < count - 1:
                time.sleep(interval)

    return sent
