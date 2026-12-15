"""`sldb notations view --projection` run inside a project with no `--store` uses the
project's `.sldb`, not the working directory: it neither locks itself nor creates `core/`
next to the project's files."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import sldb.api as api
from sldb.views.notations import save_projection_view, sync_notation, sync_palette

sys.path.insert(0, str(Path(__file__).parents[0]))
from test_notation_view_and_routes import _create_sample_spec_and_nodes, write_notation  # noqa: E402

SRC = Path(__file__).resolve().parents[4] / "components"

VIEW = {"id": "entities_view", "name": "entities_view", "title": "E",
        "nodes": [{"model": "SpecNodeDoc", "where": 'kind = "entity"'}], "relations": ["association"],
        "direction": "both", "notation": "NotationDoc:demo-class", "layout": {}, "params": {},
        "sections": [], "description": ""}


def _project(tmp_path: Path) -> Path:
    root = tmp_path / "project"
    root.mkdir()
    api.init_store(root)
    store = root / ".sldb"
    sync_palette(store, "default")
    sync_notation(store, write_notation(root / "notations", "demo-class"))
    _create_sample_spec_and_nodes(store)
    save_projection_view(store, "entities_view", VIEW)
    return root


def test_projection_view_without_store_uses_the_project_store(tmp_path: Path):
    root = _project(tmp_path)
    run = subprocess.run([sys.executable, "-m", "sldb", "notations", "view", "entities_view", "--projection"],
                         cwd=root, capture_output=True, text=True,
                         env={**os.environ, "PYTHONPATH": str(SRC)})
    assert run.returncode == 0, run.stderr
    assert not (root / "core").exists()
