"""The FastMCP primitives server: exactly the catalog's 24 tools, code mode on, over a synthetic store.

The catalog is read from `contracts/primitive_catalog.json`, not restated here: the list of tools
of the server built without code mode must be those 24 names and no recipe. With code mode the
client sees FastMCP's discovery tools plus `execute`, and a §7-style recipe runs through that
`execute` against the synthetic store (the `mcp_world` copy), writing through the primitives.
"""

from __future__ import annotations

import asyncio
import json
from pathlib import Path

import pytest

pytest.importorskip("fastmcp", reason="the `mcp` extra (fastmcp) is not installed")

from mcp_session import copy_of  # noqa: E402

ROOT = Path(__file__).resolve().parents[4]


@pytest.fixture(scope="module")
def prim_store(built_world: Path, tmp_path_factory: pytest.TempPathFactory) -> Path:
    """A writable copy of the synthetic world, for this module only."""
    return copy_of(built_world, tmp_path_factory, "mcp-primitives") / ".sldb"


def catalog_names() -> list[str]:
    data = json.loads((ROOT / "contracts" / "primitive_catalog.json").read_text(encoding="utf-8"))
    return [row["name"] for row in data["primitives"]]


def run(coro):
    return asyncio.run(coro)


async def listed(server) -> list[str]:
    from fastmcp import Client

    async with Client(server) as client:
        return sorted(tool.name for tool in await client.list_tools())


def test_the_server_lists_exactly_the_24_catalog_primitives(prim_store: Path) -> None:
    from sldb.mcp.primitives.server import build_server

    names = catalog_names()
    assert len(names) == 24
    assert run(listed(build_server(prim_store, level=2, code_mode=False))) == sorted(names)


def test_code_mode_recipe_of_the_catalog_runs_on_the_synthetic_store(prim_store: Path) -> None:
    from fastmcp import Client

    import sldb.api as api
    from sldb.mcp.primitives.server import build_server

    code = (
        'doc = await call_tool("documents_read", {"request": {"doc": "Item:i0"}})\n'
        'patched = await call_tool("documents_patch", {"request": {"doc": "Item:i0", "set": {"owner": "prim-team"}}})\n'
        'nav = await call_tool("navigate", {"request": {"from": "Stage:open", "follow": ["moves_to"], "depth": 2}})\n'
        'return {"title": doc["data"]["payload"]["title"], "patched": patched["ok"], '
        '"version": patched["data"]["version"], "nodes": nav["data"]["nodes"], "scope_complete": nav["data"]["scope"]["complete"]}\n'
    )

    async def exercise():
        server = build_server(prim_store, level=2, actor="agent:primitives-tests", code_mode=True)
        async with Client(server) as client:
            visible = sorted(tool.name for tool in await client.list_tools())
            result = await client.call_tool("execute", {"code": code})
        return visible, result

    visible, result = run(exercise())
    assert visible == ["execute", "get_schema", "search"]
    assert not result.is_error, result.content
    answer = result.structured_content
    assert answer["title"] == "Item 0" and answer["patched"] is True and answer["scope_complete"] is True
    assert "sldb://document/Stage:done" in answer["nodes"]
    assert api.runtime_document(prim_store, None, "Item/i0").payload["owner"] == "prim-team"


def test_envelope_levels_and_refusals(prim_store: Path) -> None:
    from sldb.mcp.primitives import PrimitiveOps

    reader = PrimitiveOps(prim_store, level=0)
    refused = reader.documents_patch({"doc": "Item:i0", "set": {"owner": "nobody"}})
    assert refused["ok"] is False and refused["exit"] == 6 and refused["error"]["type"] == "sldb/level"

    writer = PrimitiveOps(prim_store, level=2, actor="agent:primitives-tests")
    missing = writer.documents_read({"doc": "Item:no-such-item"})
    assert missing["ok"] is False and missing["exit"] == 1

    unconfirmed = writer.documents_delete({"doc": "Item:i0"})
    assert unconfirmed["ok"] is False and unconfirmed["exit"] == 4
    assert writer.documents_read({"doc": "Item:i0"})["ok"] is True

    asserted = writer.facts_assert({"facts": [{"r": "moves_to", "a": "Stage:open", "b": "Stage:done", "name": "e-prim-test"}]})
    assert asserted["ok"] is True and asserted["data"]["asserted"] == ["RelationDoc:e-prim-test"]
    retracted = writer.facts_retract({"facts": ["RelationDoc:e-prim-test"]})
    assert retracted["ok"] is True and retracted["data"]["retracted"] == ["RelationDoc:e-prim-test"]
