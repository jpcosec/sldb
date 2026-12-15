"""El argparse de la CLI nueva: opciones del servidor y un subcomando por primitiva."""

from __future__ import annotations

import argparse
import json
import sys
from typing import Any, Callable

from .catalog import COMMANDS
from .client import PrimitiveClient
from .request import build_request

EXAMPLE = "example: primcli --store .sldb --level 0 documents_read --arg doc=Item:i0"


def _add_primitive(sub: argparse._SubParsersAction, name: str) -> None:
    parser = sub.add_parser(name, help=f"call the server primitive {name!r} with one JSON object")
    parser.add_argument("request", nargs="?", help="the JSON object, e.g. '{\"doc\": \"Item:i0\"}'")
    parser.add_argument("--arg", action="append", default=[], metavar="KEY=VALUE", help="one field of the JSON object; repeatable, wins over the base JSON")
    parser.add_argument("--input", metavar="PATH", help="file with the JSON object ('-' reads stdin)")


def build_parser() -> argparse.ArgumentParser:
    """El parser entero: `--store`/`--level`/`--actor` del servidor, y las 24 primitivas."""
    parser = argparse.ArgumentParser(prog="primcli", description=EXAMPLE, epilog="No own operations: each command is one call to the primitive of the same name.")
    parser.add_argument("--store", required=True, help="the store directory (`<project>/.sldb`); the server serves this store only")
    parser.add_argument("--level", type=int, choices=(0, 1, 2), default=0, help="write level fixed by the operator: 0 reads only (default), 1 content, 2 rules and models as data")
    parser.add_argument("--actor", default=None, help="who signs what this client writes (default: the server's)")
    sub = parser.add_subparsers(dest="command", required=True)
    for name in COMMANDS:
        _add_primitive(sub, name)
    return parser


def _emit(envelope: dict[str, Any]) -> int:
    print(json.dumps(envelope, ensure_ascii=False, indent=2))
    return 0 if envelope.get("ok") else int(envelope.get("exit") or 70)


def _request(ss: argparse.Namespace) -> dict[str, Any] | None:
    try:
        return build_request(ss.request, ss.arg, ss.input)
    except Exception as error:
        print(f"primcli: {error}", file=sys.stderr)
        return None


def _run(args: argparse.Namespace, factory: Callable[..., Any]) -> int:
    request = _request(args)
    if request is None:
        return 6
    try:
        return _emit(factory(args.store, level=args.level, actor=args.actor).call(args.command, request))
    except Exception as error:
        print(f"primcli: {error}", file=sys.stderr)
        return 70


def main(argv: list[str] | None = None, client_factory: Callable[..., Any] = PrimitiveClient) -> int:
    """CLI nueva: parsear, traducir a JSON y llamar una primitiva; el sobre sale tal cual."""
    return _run(build_parser().parse_args(argv), client_factory)
