"""Deleting `.sldb_cache/` (the cache, `.sldb/runtime/` until 2026-11-04) and rebuilding brings every derived index back (graph-ui report).

The user cache (outside the store) and the in-process dirty set both vouched for shards that
were gone, so a rebuild wrote only the edges: no sections, no semantic shards, and a graph
snapshot without `has_section` or `semantic_parent`.

Since 2026-12-07 those records are rows of `.sldb/core/index.sqlite`: wiping the cache does not
take them along, and a rebuild after the wipe still leaves every one of them readable.
"""

from __future__ import annotations

import shutil
import sys

import sldb.api as api
from sldb.store.io.shards import shard_exists
from sldb.store.layout import cache_dir, edges_shard_path, sections_shard_path, semantic_shard_path

MODULE = "sldb_runtime_wiped_models"
_MODELS = '''from pydantic import Field
from sldb.models.structured_doc import StructuredNLDoc


class Note(StructuredNLDoc):
    __template__ = "# ⸢rev•title⸥\\n\\n## What\\n\\n⸢rev•what⸥\\n"
    title: str = Field(description="Title.")
    what: str = Field(description="What.")
'''


def test_a_rebuild_after_wiping_runtime_restores_sections_and_semantic_shards(tmp_path, monkeypatch):
    monkeypatch.setenv("XDG_CACHE_HOME", str(tmp_path / "cache"))
    (tmp_path / f"{MODULE}.py").write_text(_MODELS, encoding="utf-8")
    sys.path.insert(0, str(tmp_path))
    try:
        root = tmp_path / "world"
        root.mkdir()
        sp = api.init_store(root).store_path
        api.add_model(sp, f"{MODULE}:Note", str(tmp_path))
        api.create_document(sp, "Note", root / "n.md", {"title": "n", "what": "W."}, "n", str(tmp_path))
        api.rebuild_edges(sp, str(tmp_path))
        cache = cache_dir(sp)
        assert cache == root / ".sldb_cache" and not (sp / "runtime").exists()
        derived = lambda: {path.__name__: shard_exists(path(sp, "Note", "n")) for path in (sections_shard_path, semantic_shard_path, edges_shard_path)}  # noqa: E731
        assert all(derived().values())
        shutil.rmtree(cache)
        assert all(derived().values())  # the wipe takes no derived record along
        api.rebuild_edges(sp, str(tmp_path))
        assert all(derived().values())
        assert any(e.relation == "has_section" for e in api.load_edge_index(sp).edges)
    finally:
        sys.path.remove(str(tmp_path))
        sys.modules.pop(MODULE, None)
