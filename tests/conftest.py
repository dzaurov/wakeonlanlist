"""Shared fixtures for wol tests."""

import pytest
from click.testing import CliRunner


@pytest.fixture
def runner():
    """Click CliRunner instance."""
    return CliRunner()


@pytest.fixture
def config_path(tmp_path):
    """Temporary config file path for test isolation."""
    return tmp_path / ".wol" / "config.json"
