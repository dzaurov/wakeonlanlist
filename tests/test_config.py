"""Tests for wol.config module."""

import json

import pytest

from wol.config import load_config, save_config
from wol.exceptions import ConfigError


class TestLoadConfig:
    """Tests for load_config()."""

    def test_returns_defaults_when_missing(self, tmp_path):
        cfg = load_config(tmp_path / "missing.json")
        assert cfg == {"aliases": {}}

    def test_reads_existing_file(self, tmp_path):
        path = tmp_path / "config.json"
        path.write_text(json.dumps({"aliases": {"pc": {"mac": "AA:BB:CC:DD:EE:FF"}}}))
        cfg = load_config(path)
        assert cfg["aliases"]["pc"]["mac"] == "AA:BB:CC:DD:EE:FF"

    def test_adds_missing_aliases_key(self, tmp_path):
        path = tmp_path / "config.json"
        path.write_text("{}")
        cfg = load_config(path)
        assert "aliases" in cfg

    def test_raises_on_invalid_json(self, tmp_path):
        path = tmp_path / "config.json"
        path.write_text("not json")
        with pytest.raises(ConfigError):
            load_config(path)

    def test_raises_on_non_object(self, tmp_path):
        path = tmp_path / "config.json"
        path.write_text(json.dumps([1, 2, 3]))
        with pytest.raises(ConfigError, match="JSON object"):
            load_config(path)


class TestSaveConfig:
    """Tests for save_config()."""

    def test_creates_file_and_parents(self, tmp_path):
        path = tmp_path / "sub" / "dir" / "config.json"
        data = {"aliases": {"pc": {"mac": "AA:BB:CC:DD:EE:FF"}}}
        save_config(data, path)
        loaded = json.loads(path.read_text(encoding="utf-8"))
        assert loaded == data

    def test_overwrites_existing(self, tmp_path):
        path = tmp_path / "config.json"
        save_config({"aliases": {}}, path)
        save_config({"aliases": {"x": {"mac": "00:00:00:00:00:01"}}}, path)
        loaded = json.loads(path.read_text(encoding="utf-8"))
        assert "x" in loaded["aliases"]

    def test_roundtrip(self, tmp_path):
        path = tmp_path / "config.json"
        data = {"aliases": {"server": {"mac": "11:22:33:44:55:66", "ip": "10.0.0.1"}}}
        save_config(data, path)
        assert load_config(path) == data
