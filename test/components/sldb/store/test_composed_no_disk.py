"""The composed edge index is never written as a loose JSON file, and the dirty sets do not
live in `documents_dirty.json` either: a fresh compose reads the per-document rows of the
SQLite index, and a recompose after one document moved re-reads only the rows whose rev
moved — the same few at N documents as at 4N, instead of loading a composed whole."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

import sldb.api as api
from sldb.store.edge_index.compose import compose_edge_index, invalidate_composed_edge_indexes
from sldb.store.edge_index.layer_reading import LayerRows
from sldb.store.layout import cache_dir
from sldb.stores.edge_reading import model_type_of
from sldb.ports.command_scope import command_scope

MODULE = "sldb_composed_no_disk_models"
MODELS = '''from pydantic import Field
from sldb.models.structured_doc import StructuredNLDoc


class TaskDoc(StructuredNLDoc):
    __contract__ = ["title", "status"]
    __references__ = ["depends_on"]
    __reference_models__ = {"depends_on": ["TaskDoc"]}
    __template__ = "---\\nstatus: ⸢rev•status⸥\\ndepends_on: ⸢rev•depends_on⸥\\n---\\n\\n# ⸢rev•title⸥"
    title: str = Field(description="Title.")
    status: str = Field(default="", description="Status.")
    depends_on: list[str] = Field(default_factory=list, description="Tasks it waits for.")
'''


@pytest.fixture
def store(tmp_path: Path):
    (tmp_path / f"{MODULE}.py").write_text(MODELS, encoding="utf-8")
    sys.path.insert(0, str(tmp_path))
    invalidate_composed_edge_indexes()
    try:
        yield tmp_path
    finally:
        sys.path.remove(str(tmp_path))
        sys.modules.pop(MODULE, None)
        invalidate_composed_edge_indexes()


def _build(root: Path, n: int) -> Path:
    created = api.init_store(root).store_path
    api.add_model(created, f"{MODULE}:TaskDoc", str(root))
    for i in range(n):
        api.create_document(created, "TaskDoc", root / f"t{i}.md",
                            {"title": f"task {i}", "status": "open"}, f"t{i}", str(root))
    return created


def _no_loose_json(store_path: Path) -> None:
    assert not list((cache_dir(store_path) / "composed").glob("*.json")) if (cache_dir(store_path) / "composed").exists() else True
    assert not (cache_dir(store_path) / "documents_dirty.json").exists()


def test_composing_writes_no_composed_json_and_no_dirty_json(store: Path):
    created = _build(store, 25)
    invalidate_composed_edge_indexes()
    index = compose_edge_index(created, True, (), model_type_of)  # one-shot: no command scope
    assert len(index.nodes) > 25
    _no_loose_json(created)


@pytest.mark.parametrize("n", [30, 120])
def test_one_moved_document_rereads_only_its_rows_at_n_and_4n(store: Path, n: int, monkeypatch):
    root = store / f"n{n}"
    root.mkdir()
    created = _build(root, n)
    with command_scope():
        compose_edge_index(created, True, (), model_type_of)
    api.save_document_payload(created, "TaskDoc", "t0", {"title": "renamed", "status": "done"}, str(root))
    calls = {"shards": 0}
    real = LayerRows.shard

    def counted(self, key, rev):
        calls["shards"] += 1
        return real(self, key, rev)

    monkeypatch.setattr(LayerRows, "shard", counted)
    with command_scope():
        index = compose_edge_index(created, True, (), model_type_of)
    assert any("t0" == node_id.rsplit("/", 1)[-1] for node_id in index.nodes)
    assert calls["shards"] <= 5, (n, calls)  # the store/model shards and the moved document, not N
    _no_loose_json(created)
