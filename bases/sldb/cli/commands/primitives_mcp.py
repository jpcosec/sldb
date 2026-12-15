"""CLI entry point of `sldb primitives-mcp`: serve the 24 catalog primitives over FastMCP."""

from __future__ import annotations

import sys
from typing import Any

from sldb.cli.commands.mcp import INSTALL, process_actor


class PrimitivesMcpCLI:
    """`sldb primitives-mcp`: the 24 catalog primitives over FastMCP, with code mode by default."""

    def run(self, args: Any) -> int:
        try:
            from sldb.mcp.primitives.server import serve
        except ModuleNotFoundError as error:
            if (error.name or "").split(".")[0] not in ("fastmcp", "mcp", "pydantic_monty"):
                raise
            print(INSTALL, file=sys.stderr)
            return 2
        serve(args.store, args.level, process_actor(args), code_mode=not getattr(args, "no_code_mode", False))
        return 0
