"""A long-lived process using `sldb.api` sees a document another process wrote (the MCP
server, a CLI command), without anyone invalidating its caches by hand; its own writes are
not mistaken for someone else's."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import sldb.api as api
from sldb.store.io import index_db
from sldb.store.io.foreign_writes import foreign_since


def _view(name: str) -> dict:
    return {"id": name, "name": name, "title": name, "notation": "", "nodes": [], "relations": [], "direction": "both",
            "layout": {}, "params": {}, "sections": [], "description": ""}


def test_a_view_another_process_saved_is_listed(tmp_path: Path) -> None:
    api.init_store(tmp_path)
    store = tmp_path / ".sldb"
    api.save_projection_view(store, "one", _view("one"))
    assert [v["ref"] for v in api.list_projection_views(store)] == ["ViewDoc:one"]
    code = f"import sldb.api as a; a.save_projection_view({str(store)!r}, 'two', {_view('two')!r})"
    subprocess.run([sys.executable, "-c", code], check=True, env={**os.environ, "PYTHONPATH": os.pathsep.join(sys.path)})
    assert [v["ref"] for v in api.list_projection_views(store)] == ["ViewDoc:one", "ViewDoc:two"]


def test_this_process_writes_are_its_own(tmp_path: Path) -> None:
    api.init_store(tmp_path)
    store = tmp_path / ".sldb"
    path = str(index_db.db_path_of(store))
    foreign_since(path, index_db.generation(store))
    api.save_projection_view(store, "mine", _view("mine"))
    assert not foreign_since(path, index_db.generation(store))
    assert foreign_since(path, index_db.generation(store) + 1)
