"""The primitive-catalog server: the 24 primitives of `contracts/primitive_catalog.json` over FastMCP.

`PrimitiveOps` holds the operations as plain methods (one JSON object in, the §1 envelope out);
`server.build_server` exposes them as FastMCP tools with code mode on. The classic `sldb mcp`
server stays as it is: this is the new face beside it, without deleting anything yet. Importing
this package does not import `fastmcp`; only `server` does, lazily through `build_server`.
"""

from __future__ import annotations

from typing import Any

from .ops import LEVELS, PRIMITIVE_NAMES, PrimitiveOps

__all__ = ["LEVELS", "PRIMITIVE_NAMES", "PrimitiveOps", "build_server", "serve"]


def __getattr__(name: str) -> Any:
    """`build_server`/`serve` on first use, so the extra is only asked for when serving."""
    if name in ("build_server", "serve"):
        from . import server

        return getattr(server, name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
