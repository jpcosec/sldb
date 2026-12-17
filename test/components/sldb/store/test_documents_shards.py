"""PLAN 15 capa 7: the documents index is per-document shards under
`.sldb/core/documents/<Model>/<doc>.yaml` — the Merkle tree's own leaf level. The invariant:
the aggregate `load_documents_index` composed from shards equals what reading every tracked
file directly (bypassing the whole index machinery) would produce — after add, change, and
untrack — and the model's `hash_b`/store's `hash_a` match what a full scan of that same
content gives via `hashing.hash_document_entries` (order-independent by design: see
`hashing.hash_documents_index`'s docstring for why that is a deliberate change from the old,
insertion-order-dependent definition). Also: untracking removes the shard, not just the
aggregate entry, and a store whose index is lost is built again from its sources into the same
shards on its next open, with hash_b unchanged by the rebuild itself."""

from __future__ import annotations

import json
from pathlib import Path

from sldb.cli import main as cli_main
from sldb.cli.commands.store_update import update_store
from sldb.store.hashing import hash_document_entries, hash_fields, hash_text
from sldb.api import open_store
from sldb.store.io import index_db, load_documents_index, load_models_index, load_store_index
from sldb.store.io.shards import shard_exists
from sldb.store.layout import documents_shard_path


def _write_model(project: Path) -> str:
    package = project / "shardocs"
    package.mkdir()
    (package / "__init__.py").write_text("", encoding="utf-8")
    (package / "models.py").write_text(
        "from pydantic import Field\n"
        "from sldb.models.structured_doc import StructuredNLDoc\n\n"
        "class Note(StructuredNLDoc):\n"
        "    __template__ = '# ⸢rev•title⸥\\n\\n## Body\\n\\n⸢rev•body⸥'\n"
        "    title: str = Field(description='Title')\n"
        "    body: str = Field(description='Body')\n",
        encoding="utf-8",
    )
    return "shardocs.models:Note"


class _Args:
    def __init__(self, store: Path, pythonpath: Path):
        self.store, self.pythonpath, self.wait, self.verbose = str(store), str(pythonpath), False, False


def _store(tmp_path: Path, n: int) -> tuple[Path, Path]:
    model_ref = _write_model(tmp_path)
    store = tmp_path / ".sldb"
    assert cli_main(["stores", "init", "--path", str(tmp_path)]) == 0
    assert cli_main(["models", "add", model_ref, "--store", str(store), "--pythonpath", str(tmp_path)]) == 0
    for i in range(n):
        _create_doc(tmp_path, store, i)
    return store, tmp_path


def _create_doc(root: Path, store: Path, i: int) -> None:
    # The content used to be kept distinct from test_merkle_shards.py's on purpose, to dodge
    # process-wide caches keyed on a model's name instead of its class. They are keyed on the
    # class now (tests/store/test_cache_identity.py); the distinct content just stays.
    doc = root / f"note-{i}.md"
    payload = {"title": f"Shard Note {i}", "body": f"Body of shard note {i}"}
    assert cli_main(["docs", "create", "--model", "Note", "-o", str(doc), "--name", f"note-{i}", json.dumps(payload), "--store", str(store), "--pythonpath", str(root)]) == 0


def _model_entry(store: Path):
    return next(m for m in load_store_index(store).models if m.name == "Note")


def _reference(root: Path, store: Path) -> dict[str, tuple[str, str]]:
    """Every tracked Note's (hash_c, hash_d), computed directly from its file — no index,
    no cache, no shard."""
    from sldb.stores.schema.model_registry.model_reference import resolve_model_ref

    note_type = resolve_model_ref("shardocs.models:Note", str(root))
    m_idx = load_models_index(root / _model_entry(store).models_index)
    d_idx = load_documents_index(root / m_idx.documents_index)
    out = {}
    for doc in d_idx.documents:
        text = (root / doc.path).read_text(encoding="utf-8")
        out[doc.name] = (hash_text(text), hash_fields(note_type, text))
    return out


def _composed(root: Path, store: Path) -> dict[str, tuple[str, str]]:
    m_idx = load_models_index(root / _model_entry(store).models_index)
    d_idx = load_documents_index(root / m_idx.documents_index)
    return {d.name: (d.hash_c, d.hash_d) for d in d_idx.documents}


def test_shard_aggregate_equals_direct_extraction(tmp_path: Path):
    store, root = _store(tmp_path, 8)
    update_store(_Args(store, root))
    assert _composed(root, store) == _reference(root, store)


def test_shard_aggregate_equals_direct_extraction_after_writes(tmp_path: Path):
    store, root = _store(tmp_path, 5)
    update_store(_Args(store, root))
    _create_doc(root, store, 5)  # add
    assert cli_main(["docs", "update", "note-1", '{"title": "Shard Note 1", "body": "changed shard content"}', "--store", str(store), "--pythonpath", str(root)]) == 0  # change
    assert cli_main(["docs", "untrack", "note-2", "--store", str(store), "--pythonpath", str(root)]) == 0  # untrack
    update_store(_Args(store, root))
    got = _composed(root, store)
    assert got == _reference(root, store)
    assert "note-2" not in got


def test_untrack_deletes_the_shard_not_just_the_aggregate_entry(tmp_path: Path):
    store, root = _store(tmp_path, 3)
    shard = documents_shard_path(store, "Note", "note-1")
    assert shard_exists(shard)
    assert cli_main(["docs", "untrack", "note-1", "--store", str(store), "--pythonpath", str(root)]) == 0
    assert not shard_exists(shard)


def test_hash_b_matches_a_full_scan_of_the_same_content(tmp_path: Path):
    """The roster hash, kept incrementally via documents_hash.note()/roster_hash_of() on the hot
    write path, equals what hashing every child directly (sorted, order-independent) gives for
    the same content — the proof obligation for capa 7's order-independent roster definition."""
    store, root = _store(tmp_path, 6)
    m_idx = load_models_index(root / _model_entry(store).models_index)
    ref = _reference(root, store)
    expected = hash_document_entries((n, hc, hd) for n, (hc, hd) in ref.items())
    assert m_idx.roster_hash == expected
    assert m_idx.documents_count == len(ref)


def test_hash_b_is_order_independent(tmp_path: Path):
    """Untracking and re-tracking documents in a different order than they were first created
    still gives the same hash_b for the same final content set (PLAN 15 capa 7: hash_b is
    keyed by name and sorted, not insertion order)."""
    store, root = _store(tmp_path, 4)
    m_idx_before = load_models_index(root / _model_entry(store).models_index)
    for i in (0, 1, 2, 3):
        assert cli_main(["docs", "untrack", f"note-{i}", "--store", str(store), "--pythonpath", str(root)]) == 0
    for i in (3, 1, 0, 2):  # re-track in a different order
        assert cli_main(["docs", "track", str(root / f"note-{i}.md"), "--name", f"note-{i}", "--model", "Note", "--store", str(store), "--pythonpath", str(root)]) == 0
    m_idx_after = load_models_index(root / _model_entry(store).models_index)
    assert m_idx_after.hash_b == m_idx_before.hash_b


def _declare(store: Path) -> None:
    """The store's `store.yaml`, as `stores declare` writes it: the sources the index is built from."""
    from sldb.stores.apply_declaration import DeclaredStore

    declared = DeclaredStore.at(store)
    declared.save_declaration(declared.declare())


def _wipe_index(store: Path) -> None:
    import shutil

    from sldb.ports.sqlite import forget

    forget(index_db.db_path_of(store))
    for path in (store / "core").glob(index_db.DB_NAME + "*"):
        path.unlink()
    shutil.rmtree(store.parent / ".sldb_cache", ignore_errors=True)


def test_a_lost_index_is_built_again_into_the_same_shards(tmp_path: Path):
    store, root = _store(tmp_path, 3)
    update_store(_Args(store, root))
    ref = _reference(root, store)
    m_idx_path = root / _model_entry(store).models_index
    hash_b_before = load_models_index(m_idx_path).hash_b

    _declare(store)
    _wipe_index(store)
    assert not shard_exists(documents_shard_path(store, "Note", "note-0"))
    open_store(store)
    assert shard_exists(documents_shard_path(store, "Note", "note-0"))
    assert _composed(root, store) == ref
    assert load_models_index(m_idx_path).hash_b == hash_b_before


def test_untracked_doc_does_not_return_after_rebuild_index(tmp_path: Path, capsys):
    """docs untrack + stores rebuild-index: the document neither reappears in the
    index nor is reported missing (its shard went with it)."""
    from sldb.stores.rebuild_index import rebuild_index

    store, root = _store(tmp_path, 3)
    shard = documents_shard_path(store, "Note", "note-1")
    assert shard_exists(shard)
    assert cli_main(["docs", "untrack", "note-1", "--store", str(store), "--pythonpath", str(root)]) == 0
    assert not shard_exists(shard)

    rebuild_index(store)

    assert not shard_exists(shard)
    assert "note-1" not in _composed(root, store)
    assert (root / "note-1.md").is_file()  # untrack leaves the Markdown file alone

    capsys.readouterr()
    assert cli_main(["stores", "check", "--store", str(store)]) == 0
    assert "note-1" not in capsys.readouterr().out  # not reported missing either
