"""Tests for wol.cli module."""

from unittest.mock import patch

from click.testing import CliRunner

from wol.cli import cli


class TestCLIVersion:
    """Test --version flag."""

    def test_version(self, runner):
        result = runner.invoke(cli, ["--version"])
        assert result.exit_code == 0
        assert "0.1.0" in result.output


class TestCLIHelp:
    """Test help output."""

    def test_help(self, runner):
        result = runner.invoke(cli, ["--help"])
        assert result.exit_code == 0
        assert "Wake-on-LAN" in result.output

    def test_no_args_shows_help(self, runner):
        result = runner.invoke(cli, [])
        assert result.exit_code == 0
        assert "Wake-on-LAN" in result.output


class TestCLIWakeByMAC:
    """Test waking by MAC address."""

    @patch("wol.cli.send_magic_packet", return_value=1)
    def test_send_by_mac(self, mock_send, runner):
        result = runner.invoke(cli, ["AA:BB:CC:DD:EE:FF"])
        assert result.exit_code == 0
        assert "Sent 1 magic packet(s)" in result.output
        mock_send.assert_called_once()

    @patch("wol.cli.send_magic_packet", return_value=3)
    def test_send_multiple(self, mock_send, runner):
        result = runner.invoke(cli, ["--count", "3", "AA:BB:CC:DD:EE:FF"])
        assert result.exit_code == 0
        assert "Sent 3 magic packet(s)" in result.output

    @patch("wol.cli.send_magic_packet", return_value=1)
    def test_custom_port_and_broadcast(self, mock_send, runner):
        result = runner.invoke(
            cli,
            ["--port", "7", "--broadcast", "192.168.1.255", "AA:BB:CC:DD:EE:FF"],
        )
        assert result.exit_code == 0
        mock_send.assert_called_once_with(
            "AA:BB:CC:DD:EE:FF",
            port=7,
            broadcast="192.168.1.255",
            interface="",
            count=1,
            interval=0.0,
        )


class TestCLIWakeByIP:
    """Test waking by IP address."""

    @patch("wol.cli.send_magic_packet", return_value=1)
    @patch("wol.cli.resolve_ip", return_value="aa-bb-cc-dd-ee-ff")
    def test_resolve_and_send(self, mock_resolve, mock_send, runner):
        result = runner.invoke(cli, ["192.168.1.100"])
        assert result.exit_code == 0
        assert "Resolved" in result.output
        mock_resolve.assert_called_once_with("192.168.1.100")


class TestCLIWakeByAlias:
    """Test waking by alias name."""

    @patch("wol.cli.send_magic_packet", return_value=1)
    def test_alias_wake(self, mock_send, runner, config_path):
        # First add an alias
        result = runner.invoke(
            cli,
            ["--config-path", str(config_path),
             "alias", "add", "my-pc", "AA:BB:CC:DD:EE:FF"],
        )
        assert result.exit_code == 0

        # Then wake by alias
        result = runner.invoke(
            cli, ["--config-path", str(config_path), "my-pc"]
        )
        assert result.exit_code == 0
        assert "Alias" in result.output

    def test_unknown_alias_errors(self, runner, config_path):
        result = runner.invoke(
            cli, ["--config-path", str(config_path), "unknown-host"]
        )
        assert result.exit_code != 0
        assert "Error" in result.output


class TestCLIAliasAdd:
    """Test alias add subcommand."""

    def test_add(self, runner, config_path):
        result = runner.invoke(
            cli,
            ["--config-path", str(config_path),
             "alias", "add", "pc", "AA:BB:CC:DD:EE:FF"],
        )
        assert result.exit_code == 0
        assert "Added alias" in result.output

    def test_add_with_ip(self, runner, config_path):
        result = runner.invoke(
            cli,
            ["--config-path", str(config_path),
             "alias", "add", "srv", "11:22:33:44:55:66", "--ip", "10.0.0.1"],
        )
        assert result.exit_code == 0
        assert "Added" in result.output

    def test_add_duplicate(self, runner, config_path):
        runner.invoke(
            cli,
            ["--config-path", str(config_path),
             "alias", "add", "pc", "AA:BB:CC:DD:EE:FF"],
        )
        result = runner.invoke(
            cli,
            ["--config-path", str(config_path),
             "alias", "add", "pc", "11:22:33:44:55:66"],
        )
        assert result.exit_code != 0
        assert "Error" in result.output

    def test_add_invalid_mac(self, runner, config_path):
        result = runner.invoke(
            cli,
            ["--config-path", str(config_path),
             "alias", "add", "bad", "not-a-mac"],
        )
        assert result.exit_code != 0


class TestCLIAliasList:
    """Test alias list subcommand."""

    def test_list_empty(self, runner, config_path):
        result = runner.invoke(
            cli, ["--config-path", str(config_path), "alias", "list"]
        )
        assert result.exit_code == 0
        assert "No aliases" in result.output

    def test_list_with_entries(self, runner, config_path):
        runner.invoke(
            cli,
            ["--config-path", str(config_path),
             "alias", "add", "pc", "AA:BB:CC:DD:EE:FF"],
        )
        result = runner.invoke(
            cli, ["--config-path", str(config_path), "alias", "list"]
        )
        assert result.exit_code == 0
        assert "pc" in result.output
        assert "AA:BB:CC:DD:EE:FF" in result.output


class TestCLIAliasRemove:
    """Test alias remove subcommand."""

    def test_remove(self, runner, config_path):
        runner.invoke(
            cli,
            ["--config-path", str(config_path),
             "alias", "add", "pc", "AA:BB:CC:DD:EE:FF"],
        )
        result = runner.invoke(
            cli,
            ["--config-path", str(config_path),
             "alias", "remove", "pc"],
        )
        assert result.exit_code == 0
        assert "Removed" in result.output

    def test_remove_missing(self, runner, config_path):
        result = runner.invoke(
            cli,
            ["--config-path", str(config_path),
             "alias", "remove", "nope"],
        )
        assert result.exit_code != 0
        assert "Error" in result.output
