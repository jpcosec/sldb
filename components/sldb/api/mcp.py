"""The public door to extend the MCP server: what an extension of `sldb mcp` needs.

An extension (the `module:function` of `--extension`, or one handed to `build_server`)
imports everything from here instead of reaching into `sldb.mcp` internals: `serve` and
`build_server` with `extensions=`, the write levels (`READ`, `CONTENT`, `RULES`), the tool
annotations (`READ_ONLY`, `PROPOSES`, `WRITES`), the paging helpers (`DEFAULT_LIMIT`,
`page`), the typed changes a batch validator receives (`AssertEdge`, `BatchChange`,
`CreateDocument`, `DeleteDocument`, `RetractEdge`, `UpdateDocument`, `Proposal`, `Change`),
the extension contract (`Extension`, `BatchValidator`, `ServerContext`, `SignalServer`)
`WriteTools` (the write tools, to mount on a server of one's own) and `extend_tool_description`, which appends text to a registered tool's description
without touching the server's private tool manager.

The names are imported on first use (PEP 562, like `sldb` itself): the MCP server needs
the optional `mcp` extra, and importing this module must not demand it or load the server
until an extension actually serves tools. Nothing here is re-exported from `sldb.api`:
the door is this submodule, so the core API stays usable without the extra installed.
"""

from __future__ import annotations

from importlib import import_module

_EXPORTS = {
    # The server: build it (extensions are callables) or serve it (extensions are specs).
    "serve": "sldb.mcp.server",
    "build_server": "sldb.mcp.server",
    "extend_tool_description": "sldb.mcp.server",
    "SignalServer": "sldb.mcp.signal_server",
    "ServerContext": "sldb.mcp.context",
    "Extension": "sldb.mcp.extension",
    "BatchValidator": "sldb.mcp.extension",
    "load_extension": "sldb.mcp.extension",
    "discover_extensions": "sldb.mcp.extension",
    # The write levels the operator fixes when the server starts.
    "READ": "sldb.mcp.mutability",
    "CONTENT": "sldb.mcp.mutability",
    "RULES": "sldb.mcp.mutability",
    "LEVELS": "sldb.mcp.mutability",
    "LevelError": "sldb.mcp.mutability",
    "server_level": "sldb.mcp.mutability",
    "model_level": "sldb.mcp.mutability",
    "require": "sldb.mcp.mutability",
    # The annotations of the tools each level serves.
    "READ_ONLY": "sldb.mcp.registry",
    "PROPOSES": "sldb.mcp.registry",
    "WRITES": "sldb.mcp.registry",
    # Paging: every set a tool returns travels as one page.
    "DEFAULT_LIMIT": "sldb.mcp.paging",
    "MAX_LIMIT": "sldb.mcp.paging",
    "page": "sldb.mcp.paging",
    # The write tools a test or an extension mounts on its own server.
    "WriteTools": "sldb.mcp.write.tools",
    "check_window": "sldb.mcp.paging",
    # The typed changes of `propose_changes` and the `BatchChange`s of `apply_changes`.
    "AssertEdge": "sldb.mcp.changes",
    "BatchChange": "sldb.mcp.changes",
    "Change": "sldb.mcp.changes",
    "CreateDocument": "sldb.mcp.changes",
    "DeleteDocument": "sldb.mcp.changes",
    "Proposal": "sldb.mcp.changes",
    "RetractEdge": "sldb.mcp.changes",
    "UpdateDocument": "sldb.mcp.changes",
}

__all__ = sorted(_EXPORTS)


def __getattr__(name: str):
    module = _EXPORTS.get(name)
    if module is None:
        raise AttributeError(f"module 'sldb.api.mcp' has no attribute {name!r}")
    value = getattr(import_module(module), name)
    globals()[name] = value
    return value


def __dir__() -> list[str]:
    return sorted([*globals(), *__all__])
