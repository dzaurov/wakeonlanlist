"""Click CLI for wol: main group + alias subgroup."""

import ipaddress
from pathlib import Path

import click

from wol import __version__
from wol.alias import add_alias, get_alias, list_aliases, remove_alias
from wol.arp import resolve_ip
from wol.config import DEFAULT_CONFIG_PATH
from wol.exceptions import WolError
from wol.mac import format_mac, is_mac, parse_mac
from wol.magic_packet import send_magic_packet


def _is_ip(value: str) -> bool:
    """Return True if *value* looks like an IPv4 address."""
    try:
        ipaddress.IPv4Address(value)
        return True
    except ValueError:
        return False


class WolGroup(click.Group):
    """Custom group that treats unknown commands as wake targets."""

    def parse_args(self, ctx, args):
        # If the first non-option arg is NOT a known subcommand,
        # treat it as the TARGET positional argument by inserting
        # a sentinel so Click's group doesn't try to resolve it.
        #
        # We stash the target in ctx.obj and let invoke() handle it.
        ctx.ensure_object(dict)

        # Find the first non-option argument
        rest = list(args)
        idx = 0
        while idx < len(rest) and rest[idx].startswith("-"):
            # skip option and its value (for options that take values)
            opt_name = rest[idx]
            idx += 1
            # Check if this option expects a value
            for param in self.params:
                if isinstance(param, click.Option) and opt_name in param.opts:
                    if param.is_flag is False:
                        idx += 1  # skip the value
                    break

        if idx < len(rest):
            candidate = rest[idx]
            if candidate not in self.commands:
                # It's a wake target, not a subcommand
                ctx.obj["wake_target"] = candidate
                args = rest[:idx] + rest[idx + 1:]

        return super().parse_args(ctx, args)

    def invoke(self, ctx):
        # If no subcommand was invoked, handle the wake target
        super().invoke(ctx)


@click.group(cls=WolGroup, invoke_without_command=True)
@click.option("--port", "-p", default=9, show_default=True, help="UDP port.")
@click.option(
    "--broadcast", "-b", default="255.255.255.255", show_default=True,
    help="Broadcast address.",
)
@click.option("--interface", "-i", default="", help="Source IP to bind.")
@click.option("--count", "-c", default=1, show_default=True, help="Packets to send.")
@click.option("--interval", default=0.0, show_default=True, help="Seconds between packets.")
@click.option(
    "--config-path", type=click.Path(path_type=Path),
    default=None, hidden=True, help="Config file override (for testing).",
)
@click.version_option(__version__, prog_name="wol")
@click.pass_context
def cli(ctx, port, broadcast, interface, count, interval, config_path):
    """Wake-on-LAN: send magic packets to wake remote machines."""
    ctx.ensure_object(dict)
    cfg = config_path or DEFAULT_CONFIG_PATH
    ctx.obj["config_path"] = cfg

    target = ctx.obj.get("wake_target")
    if target is None:
        if ctx.invoked_subcommand is None:
            click.echo(ctx.get_help())
        return

    # Resolve target → MAC
    try:
        if is_mac(target):
            mac = format_mac(parse_mac(target))
        elif _is_ip(target):
            raw = resolve_ip(target)
            mac = format_mac(parse_mac(raw))
            click.echo(f"Resolved {target} -> {mac}")
        else:
            entry = get_alias(target, config_path=cfg)
            mac = entry["mac"]
            click.echo(f"Alias {target!r} -> {mac}")

        sent = send_magic_packet(
            mac,
            port=port,
            broadcast=broadcast,
            interface=interface,
            count=count,
            interval=interval,
        )
        click.echo(
            f"Sent {sent} magic packet(s) to {mac} "
            f"via {broadcast}:{port}"
        )
    except WolError as exc:
        click.echo(f"Error: {exc}", err=True)
        ctx.exit(1)


@cli.group("alias")
@click.pass_context
def alias_group(ctx):
    """Manage saved host aliases."""


@alias_group.command("add")
@click.argument("name")
@click.argument("mac")
@click.option("--ip", default=None, help="Optional IP for reference.")
@click.pass_context
def alias_add(ctx, name, mac, ip):
    """Save a new alias NAME with the given MAC address."""
    cfg = ctx.obj["config_path"]
    try:
        entry = add_alias(name, mac, ip=ip, config_path=cfg)
        click.echo(f"Added alias {name!r} -> {entry['mac']}")
    except WolError as exc:
        click.echo(f"Error: {exc}", err=True)
        ctx.exit(1)


@alias_group.command("list")
@click.pass_context
def alias_list(ctx):
    """List all saved aliases."""
    cfg = ctx.obj["config_path"]
    aliases = list_aliases(config_path=cfg)
    if not aliases:
        click.echo("No aliases configured.")
        return
    for name, entry in sorted(aliases.items()):
        parts = [entry["mac"]]
        if "ip" in entry:
            parts.append(entry["ip"])
        click.echo(f"  {name:20s} {' / '.join(parts)}")


@alias_group.command("remove")
@click.argument("name")
@click.pass_context
def alias_remove(ctx, name):
    """Remove a saved alias by NAME."""
    cfg = ctx.obj["config_path"]
    try:
        remove_alias(name, config_path=cfg)
        click.echo(f"Removed alias {name!r}")
    except WolError as exc:
        click.echo(f"Error: {exc}", err=True)
        ctx.exit(1)
