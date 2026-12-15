"""One FastMCP server exposing exactly the 24 primitives of the catalog, with code mode on.

The tools are the primitives themselves (one JSON object in, the §1 envelope out); recipes are
not tools: they are code an agent writes against them, which is what code mode executes.
`build_server(..., code_mode=True)` (the default) adds FastMCP's `CodeMode` transform, so a
client sees the discovery tools and `execute` instead of the 24 names; with `code_mode=False`
the same server lists the 24 tools directly. The write level is the operator's, as in
`sldb.mcp.server`: it is fixed here, never a tool argument, and every write primitive declares
its level in `ops.LEVELS` and its read/write nature in its tool annotations.

Needs the `fastmcp` extra (`pip install 'structuredLanguageDB[mcp]'`); importing this module is
the only place that asks for it, so sldb without the extra keeps working.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from fastmcp import FastMCP
from fastmcp.experimental.transforms.code_mode import CodeMode

from sldb.mcp.mutability import READ
from sldb.mcp.registry import PROPOSES, READ_ONLY, WRITES

from .ops import LEVELS, PRIMITIVE_NAMES, PrimitiveOps

INSTRUCTIONS = (
    "SLDB primitives over one store: exactly the 24 operations of the primitive catalog, "
    "each receiving one JSON object and answering the common envelope "
    "{ok, command, store, revision, data, warnings} (or {ok: false, error, exit}). "
    "Writing is documents_write/documents_patch/facts_assert as one-change shortcuts, or "
    "changes_propose (writes nothing, answers the plan) then changes_apply (whole or nothing); "
    "changes_undo reverts a batch. Compose recipes in code; there are no recipe tools."
)


def _annotations(name: str) -> Any:
    """The MCP annotations of a primitive: read-only, proposing, or writing, by its level."""
    if name == "changes_propose":
        return PROPOSES
    return READ_ONLY if LEVELS[name] == READ else WRITES


def build_server(store: str | Path, level: int = READ, actor: str | None = None, *, code_mode: bool = True) -> Any:
    """A FastMCP server whose tools are the 24 primitives over `store`, at the operator's `level`."""
    ops = PrimitiveOps(store, level, actor)
    server = FastMCP(name="sldb-primitives", instructions=INSTRUCTIONS)
    for name in PRIMITIVE_NAMES:
        server.tool(getattr(ops, name), name=name, annotations=_annotations(name))
    if code_mode:
        server.add_transform(CodeMode())
    return server


def serve(store: str | Path, level: int = READ, actor: str | None = None, *, code_mode: bool = True) -> None:
    """Serve the primitives over stdio until the client goes away."""
    build_server(store, level, actor, code_mode=code_mode).run("stdio")
