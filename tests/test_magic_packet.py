"""Tests for wol.magic_packet module."""

from unittest.mock import patch, MagicMock

from wol.magic_packet import build_magic_packet, send_magic_packet


class TestBuildMagicPacket:
    """Tests for build_magic_packet()."""

    def test_length(self):
        pkt = build_magic_packet("AA:BB:CC:DD:EE:FF")
        assert len(pkt) == 102

    def test_header(self):
        pkt = build_magic_packet("AA:BB:CC:DD:EE:FF")
        assert pkt[:6] == b"\xff" * 6

    def test_mac_repeated_16_times(self):
        mac_bytes = b"\xaa\xbb\xcc\xdd\xee\xff"
        pkt = build_magic_packet("AA:BB:CC:DD:EE:FF")
        assert pkt[6:] == mac_bytes * 16

    def test_accepts_raw_bytes(self):
        mac_bytes = b"\x11\x22\x33\x44\x55\x66"
        pkt = build_magic_packet(mac_bytes)
        assert pkt[:6] == b"\xff" * 6
        assert pkt[6:] == mac_bytes * 16

    def test_different_macs_produce_different_packets(self):
        p1 = build_magic_packet("AA:BB:CC:DD:EE:FF")
        p2 = build_magic_packet("11:22:33:44:55:66")
        assert p1 != p2


class TestSendMagicPacket:
    """Tests for send_magic_packet()."""

    @patch("wol.magic_packet.socket.socket")
    def test_sends_one_packet_by_default(self, mock_socket_cls):
        mock_sock = MagicMock()
        mock_socket_cls.return_value.__enter__ = MagicMock(return_value=mock_sock)
        mock_socket_cls.return_value.__exit__ = MagicMock(return_value=False)

        sent = send_magic_packet("AA:BB:CC:DD:EE:FF")
        assert sent == 1
        mock_sock.sendto.assert_called_once()

    @patch("wol.magic_packet.socket.socket")
    def test_sends_multiple_packets(self, mock_socket_cls):
        mock_sock = MagicMock()
        mock_socket_cls.return_value.__enter__ = MagicMock(return_value=mock_sock)
        mock_socket_cls.return_value.__exit__ = MagicMock(return_value=False)

        sent = send_magic_packet("AA:BB:CC:DD:EE:FF", count=3)
        assert sent == 3
        assert mock_sock.sendto.call_count == 3

    @patch("wol.magic_packet.socket.socket")
    def test_custom_port_and_broadcast(self, mock_socket_cls):
        mock_sock = MagicMock()
        mock_socket_cls.return_value.__enter__ = MagicMock(return_value=mock_sock)
        mock_socket_cls.return_value.__exit__ = MagicMock(return_value=False)

        send_magic_packet(
            "AA:BB:CC:DD:EE:FF", port=7, broadcast="192.168.1.255"
        )
        args, _ = mock_sock.sendto.call_args
        assert args[1] == ("192.168.1.255", 7)

    @patch("wol.magic_packet.socket.socket")
    def test_binds_interface_when_specified(self, mock_socket_cls):
        mock_sock = MagicMock()
        mock_socket_cls.return_value.__enter__ = MagicMock(return_value=mock_sock)
        mock_socket_cls.return_value.__exit__ = MagicMock(return_value=False)

        send_magic_packet("AA:BB:CC:DD:EE:FF", interface="192.168.1.50")
        mock_sock.bind.assert_called_once_with(("192.168.1.50", 0))

    @patch("wol.magic_packet.socket.socket")
    def test_broadcast_socket_option_set(self, mock_socket_cls):
        mock_sock = MagicMock()
        mock_socket_cls.return_value.__enter__ = MagicMock(return_value=mock_sock)
        mock_socket_cls.return_value.__exit__ = MagicMock(return_value=False)

        send_magic_packet("AA:BB:CC:DD:EE:FF")
        import socket
        mock_sock.setsockopt.assert_called_once_with(
            socket.SOL_SOCKET, socket.SO_BROADCAST, 1
        )
