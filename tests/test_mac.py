"""Tests for wol.mac module."""

import pytest

from wol.mac import format_mac, is_mac, parse_mac
from wol.exceptions import InvalidMACError


class TestParseMac:
    """Tests for parse_mac()."""

    def test_colon_separated(self):
        assert parse_mac("AA:BB:CC:DD:EE:FF") == b"\xaa\xbb\xcc\xdd\xee\xff"

    def test_hyphen_separated(self):
        assert parse_mac("AA-BB-CC-DD-EE-FF") == b"\xaa\xbb\xcc\xdd\xee\xff"

    def test_cisco_dot_notation(self):
        assert parse_mac("AABB.CCDD.EEFF") == b"\xaa\xbb\xcc\xdd\xee\xff"

    def test_no_separator(self):
        assert parse_mac("AABBCCDDEEFF") == b"\xaa\xbb\xcc\xdd\xee\xff"

    def test_lowercase(self):
        assert parse_mac("aa:bb:cc:dd:ee:ff") == b"\xaa\xbb\xcc\xdd\xee\xff"

    def test_mixed_case(self):
        assert parse_mac("Aa:Bb:Cc:Dd:Ee:Ff") == b"\xaa\xbb\xcc\xdd\xee\xff"

    def test_whitespace_stripped(self):
        assert parse_mac("  AA:BB:CC:DD:EE:FF  ") == b"\xaa\xbb\xcc\xdd\xee\xff"

    def test_invalid_too_short(self):
        with pytest.raises(InvalidMACError):
            parse_mac("AA:BB:CC")

    def test_invalid_too_long(self):
        with pytest.raises(InvalidMACError):
            parse_mac("AA:BB:CC:DD:EE:FF:00")

    def test_invalid_chars(self):
        with pytest.raises(InvalidMACError):
            parse_mac("GG:HH:II:JJ:KK:LL")

    def test_invalid_empty(self):
        with pytest.raises(InvalidMACError):
            parse_mac("")

    def test_invalid_random_string(self):
        with pytest.raises(InvalidMACError):
            parse_mac("not-a-mac")


class TestFormatMac:
    """Tests for format_mac()."""

    def test_basic(self):
        assert format_mac(b"\xaa\xbb\xcc\xdd\xee\xff") == "AA:BB:CC:DD:EE:FF"

    def test_zeros(self):
        assert format_mac(b"\x00\x00\x00\x00\x00\x00") == "00:00:00:00:00:00"

    def test_wrong_length(self):
        with pytest.raises(InvalidMACError):
            format_mac(b"\xaa\xbb")


class TestIsMac:
    """Tests for is_mac()."""

    def test_valid_mac(self):
        assert is_mac("AA:BB:CC:DD:EE:FF") is True

    def test_ip_address(self):
        assert is_mac("192.168.1.1") is False

    def test_alias_name(self):
        assert is_mac("my-pc") is False

    def test_bare_hex(self):
        assert is_mac("AABBCCDDEEFF") is True
