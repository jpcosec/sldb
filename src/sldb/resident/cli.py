"""`sldb`'s entry point: a thin client that hands the command to the store's resident.

Imports only the standard library and `sldb.resident.client`; without a resident (see
`client.forward`) the command runs in process through `sldb.cli.main`, exactly as before.
Commands that serve, explore or create a store always run in process.
"""

from __future__ import annotations

import os
import sys

#: Long-running servers, the interactive explorer, and `init` (no store to key a resident on).
IN_PROCESS = frozenset({"serve", "mcp", "primitives-mcp", "explore", "init"})

ENTRY = "sldb.cli.main:main"


def main(argv: list[str] | None = None) -> int:
    if argv is None:
        code = _forward(sys.argv[1:])
        if code is not None:
            return code
    from sldb.cli.main import main as run

    return run(argv)


def _command(args: list[str]) -> str | None:
    """The first word that is not an option nor the value of the global `--actor`."""
    rest = list(args)
    while rest:
        token = rest.pop(0)
        if token == "--actor":
            rest = rest[1:]
        elif not token.startswith("-"):
            return token
    return None


def _forward(args: list[str]) -> int | None:
    from sldb.resident import client
    from sldb.resident.roots import option_value, store_root

    if _command(args) in IN_PROCESS:
        return None
    root, store = store_root(os.getcwd()), option_value(args, "--store")
    if root is None and store and os.path.isdir(store):
        root = store_root(os.path.dirname(os.path.abspath(store)), os.path.dirname(os.path.abspath(store)))
    package = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return client.forward("sldb", ENTRY, args, root, [package])
