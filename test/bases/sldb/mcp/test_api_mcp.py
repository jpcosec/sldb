"""`sldb.api.mcp` is the public door for an MCP server extension: everything an extension
needs is imported from there, and a tool's description is extended through the public
function instead of touching the server's private tool manager."""

from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Any

from sldb.api.mcp import (
    CONTENT,
    DEFAULT_LIMIT,
    READ,
    RULES,
    AssertEdge,
    BatchChange,
    CreateDocument,
    UpdateDocument,
    build_server,
    extend_tool_description,
    page,
    serve,
)
from sldb.api.mcp import READ_ONLY
from sldb.mcp.changes import AssertEdge as ChangesAssertEdge
from sldb.mcp.changes import BatchChange as ChangesBatchChange
from sldb.mcp.changes import CreateDocument as ChangesCreateDocument
from sldb.mcp.changes import UpdateDocument as ChangesUpdateDocument
from sldb.mcp.mutability import CONTENT as MutabilityContent
from sldb.mcp.mutability import READ as MutabilityRead
from sldb.mcp.mutability import RULES as MutabilityRules
from sldb.mcp.paging import DEFAULT_LIMIT as PagingDefaultLimit
from sldb.mcp.paging import page as paging_page
from sldb.mcp.registry import READ_ONLY as RegistryReadOnly
from sldb.mcp.server import build_server as ServerBuildServer
from sldb.mcp.server import serve as ServerServe


def test_everything_an_extension_needs_imports_from_sldb_api_mcp() -> None:
    assert serve is ServerServe
    assert build_server is ServerBuildServer
    assert READ is MutabilityRead and MutabilityRead == 0
    assert CONTENT is MutabilityContent and RULES is MutabilityRules
    assert READ_ONLY is RegistryReadOnly
    assert DEFAULT_LIMIT == PagingDefaultLimit == 50
    assert page is paging_page
    assert page([1, 2, 3], offset=1, limit=1)["items"] == [2]
    assert AssertEdge is ChangesAssertEdge
    assert BatchChange is ChangesBatchChange
    assert CreateDocument is ChangesCreateDocument
    assert UpdateDocument is ChangesUpdateDocument


def test_an_extension_extends_propose_changes_description_without_private_attributes(built_world: Path) -> None:
    extended: dict[str, bool] = {}

    def extension(server: Any, context: Any) -> None:
        extended["done"] = extend_tool_description(server, "propose_changes", "An extra rule of the extension.")

    server = build_server(built_world / ".sldb", level=CONTENT, extensions=[extension])
    tools = {tool.name: tool for tool in asyncio.run(server.list_tools())}
    assert extended["done"] is True
    assert tools["propose_changes"].description is not None
    assert tools["propose_changes"].description.endswith("An extra rule of the extension.")
    # A tool the server does not serve at this level is left alone, not an error.
    assert extend_tool_description(server, "no_such_tool", "Nothing.") is False
    assert extend_tool_description(object(), "propose_changes", "Nothing.") is False
