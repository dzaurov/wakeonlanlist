"""Tests for wol.alias module."""

import pytest

from wol.alias import add_alias, get_alias, list_aliases, remove_alias
from wol.exceptions import AliasExistsError, AliasNotFoundError, InvalidMACError


@pytest.fixture
def cfg_path(tmp_path):
    """Return a temporary config path for test isolation."""
    return tmp_path / "config.json"


class TestAddAlias:
    """Tests for add_alias()."""

    def test_add_basic(self, cfg_path):
        entry = add_alias("my-pc", "AA:BB:CC:DD:EE:FF", config_path=cfg_path)
        assert entry["mac"] == "AA:BB:CC:DD:EE:FF"
        assert "ip" not in entry

    def test_add_with_ip(self, cfg_path):
        entry = add_alias(
            "server", "11:22:33:44:55:66", ip="10.0.0.1", config_path=cfg_path
        )
        assert entry["ip"] == "10.0.0.1"

    def test_normalizes_mac(self, cfg_path):
        entry = add_alias("pc", "aa-bb-cc-dd-ee-ff", config_path=cfg_path)
        assert entry["mac"] == "AA:BB:CC:DD:EE:FF"

    def test_duplicate_raises(self, cfg_path):
        add_alias("pc", "AA:BB:CC:DD:EE:FF", config_path=cfg_path)
        with pytest.raises(AliasExistsError):
            add_alias("pc", "11:22:33:44:55:66", config_path=cfg_path)

    def test_invalid_mac_raises(self, cfg_path):
        with pytest.raises(InvalidMACError):
            add_alias("bad", "not-a-mac", config_path=cfg_path)


class TestRemoveAlias:
    """Tests for remove_alias()."""

    def test_remove_existing(self, cfg_path):
        add_alias("pc", "AA:BB:CC:DD:EE:FF", config_path=cfg_path)
        remove_alias("pc", config_path=cfg_path)
        assert "pc" not in list_aliases(config_path=cfg_path)

    def test_remove_missing_raises(self, cfg_path):
        with pytest.raises(AliasNotFoundError):
            remove_alias("nope", config_path=cfg_path)


class TestGetAlias:
    """Tests for get_alias()."""

    def test_get_existing(self, cfg_path):
        add_alias("pc", "AA:BB:CC:DD:EE:FF", config_path=cfg_path)
        entry = get_alias("pc", config_path=cfg_path)
        assert entry["mac"] == "AA:BB:CC:DD:EE:FF"

    def test_get_missing_raises(self, cfg_path):
        with pytest.raises(AliasNotFoundError):
            get_alias("nope", config_path=cfg_path)


class TestListAliases:
    """Tests for list_aliases()."""

    def test_empty(self, cfg_path):
        assert list_aliases(config_path=cfg_path) == {}

    def test_multiple(self, cfg_path):
        add_alias("a", "AA:BB:CC:DD:EE:FF", config_path=cfg_path)
        add_alias("b", "11:22:33:44:55:66", config_path=cfg_path)
        aliases = list_aliases(config_path=cfg_path)
        assert len(aliases) == 2
        assert "a" in aliases
        assert "b" in aliases
