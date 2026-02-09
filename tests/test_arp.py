"""Tests for wol.arp module."""

import pytest

from wol.arp import parse_arp_output, resolve_ip
from wol.exceptions import ARPResolutionError

SAMPLE_ARP_OUTPUT = """\

Interface: 192.168.1.50 --- 0x6
  Internet Address      Physical Address      Type
  192.168.1.1           aa-bb-cc-dd-ee-ff     dynamic
  192.168.1.100         11-22-33-44-55-66     dynamic
  192.168.1.255         ff-ff-ff-ff-ff-ff     static
  224.0.0.22            01-00-5e-00-00-16     static
"""


class TestParseArpOutput:
    """Tests for parse_arp_output()."""

    def test_parses_ips_and_macs(self):
        table = parse_arp_output(SAMPLE_ARP_OUTPUT)
        assert table["192.168.1.1"] == "aa-bb-cc-dd-ee-ff"
        assert table["192.168.1.100"] == "11-22-33-44-55-66"

    def test_includes_static_entries(self):
        table = parse_arp_output(SAMPLE_ARP_OUTPUT)
        assert "192.168.1.255" in table

    def test_empty_output(self):
        assert parse_arp_output("") == {}

    def test_header_only(self):
        text = "Interface: 192.168.1.50 --- 0x6\n  Internet Address      Physical Address      Type\n"
        assert parse_arp_output(text) == {}


class TestResolveIp:
    """Tests for resolve_ip()."""

    def test_resolves_known_ip(self):
        mac = resolve_ip("192.168.1.100", _arp_runner=lambda: SAMPLE_ARP_OUTPUT)
        assert mac == "11-22-33-44-55-66"

    def test_raises_for_unknown_ip(self):
        with pytest.raises(ARPResolutionError, match="Could not resolve"):
            resolve_ip("10.0.0.99", _arp_runner=lambda: SAMPLE_ARP_OUTPUT)

    def test_raises_on_empty_table(self):
        with pytest.raises(ARPResolutionError):
            resolve_ip("192.168.1.1", _arp_runner=lambda: "")
