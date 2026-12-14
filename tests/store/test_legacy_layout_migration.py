"""A store from before the SQLite index keeps its YAML index under `.sldb/core/`
(`store_index.yaml`, `models/<M>.yaml`, `documents/<M>/<doc>.yaml`) and may have no `store.yaml`.

Since 2026-12-07 nothing migrates that layout: `open_store` finds no SQLite index and builds it
from the sources (`sldb.api.stores.index_build`). With no declaration, the model registry and
the document roster are read from the old YAML; every hash is recomputed from the Markdown,
never copied from it.

The legacy layout is written into its own directory, a copy of a normal project (models and
Markdown) with only the old index files, as a fresh clone of such a store would be.
"""

from __future__ import annotations

import shutil
from pathlib import Path

from sldb.api.stores.open_store import open_store
from sldb.store.io import (
    index_db,
    load_documents_index,
    load_models_index,
    load_store_index,
)
from sldb.store.io.utils import yaml_dump
from sldb.store.layout import store_index_path

from tests.store.test_documents_shards import _store


def _legacy_store(tmp_path: Path) -> tuple[Path, Path, dict]:
    """A legacy YAML store beside a normal one: same models and Markdown, old index only.
    Returns the store, its root and each document's (source_hash, content_hash) in the normal one."""
    (tmp_path / "built").mkdir()
    built, built_root = _store(tmp_path / "built", 3)
    before = {doc.name: (doc.source_hash, doc.content_hash) for doc in _documents(built_root, built)}
    root = tmp_path / "legacy"
    shutil.copytree(built_root, root, ignore=shutil.ignore_patterns(".sldb", ".sldb_cache"))
    store = root / ".sldb"
    (store / "core" / "models").mkdir(parents=True)
    index = load_store_index(built)
    for model in index.models:
        _write_model_files(store, built_root, model)
    index.store_hash = "f" * 64  # a hash nothing verified: never trusted
    store_index_path(store).write_text(yaml_dump(index.model_dump()), encoding="utf-8")
    assert not index_db.has_store(store)
    return store, root, before


def _write_model_files(store: Path, built_root: Path, model) -> None:
    """One model's legacy YAML files (its node and one file per document), with junk hashes."""
    model_index = load_models_index(built_root / model.models_index)
    documents = load_documents_index(built_root / model_index.documents_index)
    shards = store / "core" / "documents" / model.name
    shards.mkdir(parents=True)
    for doc in documents.documents:
        junk = {**doc.model_dump(), "source_hash": "junk", "content_hash": "junk"}
        (shards / f"{doc.name}.yaml").write_text(yaml_dump(junk), encoding="utf-8")
    data = {**model_index.model_dump(), "roster_hash": "junk", "documents_count": 99}
    (store / "core" / "models" / f"{model.name}.yaml").write_text(yaml_dump(data), encoding="utf-8")


def _documents(root: Path, store: Path) -> list:
    return [
        doc
        for model in load_store_index(store).models
        for doc in load_documents_index(root / load_models_index(root / model.models_index).documents_index).documents
    ]


def test_open_store_builds_the_index_of_a_legacy_yaml_store(tmp_path: Path):
    store, root, _ = _legacy_store(tmp_path)

    open_store(str(store))

    assert index_db.has_store(store)
    assert [m.name for m in load_store_index(store).models] == ["Note"]
    assert load_store_index(store).store_hash != "f" * 64


def test_opening_a_built_legacy_store_again_builds_nothing(tmp_path: Path):
    store, root, _ = _legacy_store(tmp_path)
    open_store(str(store))
    generation = index_db.generation(store)

    open_store(str(store))

    assert index_db.generation(store) == generation


def test_untrack_removes_the_legacy_shard_file_and_rebuild_index_does_not_resurrect_it(tmp_path: Path):
    """`docs untrack` takes the document's shard with it even when the shard is still the
    YAML file of a pre-SQLite store: `stores rebuild-index` reads its roster from those
    files, so a file left behind resurrects the document (and, once its Markdown is gone,
    reports it `store/missing`)."""
    from sldb.api.stores.rebuild_index import rebuild_index
    from sldb.cli import main as cli_main
    from sldb.store.layout import documents_shard_path

    store, root, _ = _legacy_store(tmp_path)
    open_store(str(store))  # builds the SQLite index from the YAML shards; the files stay
    shard = documents_shard_path(store, "Note", "note-1")
    assert shard.is_file()

    assert cli_main(["docs", "untrack", "note-1", "--store", str(store), "--pythonpath", str(root)]) == 0
    assert not shard.is_file()
    (root / "note-1.md").unlink()  # retired for good once untracked

    rebuild_index(store)

    assert "note-1" not in {doc.name for doc in _documents(root, store)}
    assert cli_main(["stores", "check", "--store", str(store), "--pythonpath", str(root)]) == 0


def test_legacy_documents_are_readable_with_hashes_from_the_markdown(tmp_path: Path):
    store, root, before = _legacy_store(tmp_path)

    open_store(str(store))

    assert {doc.name: (doc.source_hash, doc.content_hash) for doc in _documents(root, store)} == before
    node = load_models_index(root / load_store_index(store).models[0].models_index)
    assert node.roster_hash != "junk" and node.documents_count == len(before)
