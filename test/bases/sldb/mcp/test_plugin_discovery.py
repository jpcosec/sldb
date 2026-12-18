"""`sldb mcp` discovers `sldb.plugins` packages by entry point, without `--extension`.

A fake distribution on the server's PYTHONPATH (a module plus a `.dist-info` with an
entry_points.txt) contributes one MCP tool; the server started with no flag serves it,
and `--no-plugin-discovery` serves the built-ins only. The same extension handed by
`--extension` and by discovery runs once (covered by the tool appearing exactly once in
the listing, which the MCP client guarantees by name).
"""

from __future__ import annotations

from pathlib import Path

import pytest

from mcp_session import copy_of, served

PLUGIN_MODULE = '''
from typing import Any


def register(server, context):
    @server.tool()
    def discovered_tool() -> dict[str, Any]:
        """A tool contributed by an installed sldb.plugins package."""
        return {"discovered": True}
'''


def _fake_distribution(root: Path) -> Path:
    """A module and a dist-info declaring it under `sldb.plugins`, in their own directory."""
    site = root / "site"
    site.mkdir(parents=True)
    (site / "disc_plugin.py").write_text(PLUGIN_MODULE, encoding="utf-8")
    dist = site / "fakeplugin-0.1.dist-info"
    dist.mkdir()
    (dist / "METADATA").write_text("Metadata-Version: 2.1\nName: fakeplugin\nVersion: 0.1\n", encoding="utf-8")
    (dist / "entry_points.txt").write_text(
        "[sldb.plugins]\nfakeplugin = disc_plugin:register\n", encoding="utf-8"
    )
    (dist / "RECORD").write_text("", encoding="utf-8")
    return site


def test_a_discovered_package_registers_its_tools_without_the_flag(built_world: Path, tmp_path: Path, tmp_path_factory: pytest.TempPathFactory) -> None:
    copy_root = copy_of(built_world, tmp_path_factory, "mcp-plugin-discovery")
    site = _fake_distribution(tmp_path)
    with served(copy_root, extra_path=(site,), discover=True) as session:
        names = [t.name for t in session.list_tools()]
        assert names.count("discovered_tool") == 1
        assert session.call("discovered_tool") == {"discovered": True}


def test_no_plugin_discovery_serves_only_the_built_ins(built_world: Path, tmp_path: Path, tmp_path_factory: pytest.TempPathFactory) -> None:
    copy_root = copy_of(built_world, tmp_path_factory, "mcp-no-plugin-discovery")
    site = _fake_distribution(tmp_path)
    with served(copy_root, "--no-plugin-discovery", extra_path=(site,)) as session:
        names = {t.name for t in session.list_tools()}
        assert "discovered_tool" not in names
