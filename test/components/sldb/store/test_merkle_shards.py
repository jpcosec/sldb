"""PLAN 15 capa 5: semantic and sections indexes are per-document shards under
`.sldb/runtime/{semantic,sections}/<Model>/<doc>.yaml`. The invariant: the aggregate
`load_semantic_index`/`load_sections_index` compose from shards equals what extracting every
document directly (bypassing the whole index machinery) would produce — after add, change,
and untrack. Also: untracking removes the shard, and a store whose index is lost is built
again from its sources into the same shards on its next open."""

from __future__ import annotations

from pathlib import Path

from sldb.cli import main as cli_main
from sldb.cli.commands.store_update import update_store
from sldb.stores.schema.model_registry.model_reference import resolve_model_ref
from sldb.api import open_store
from sldb.store.io import index_db, load_documents_index, load_models_index, load_sections_index, load_semantic_index, load_store_index, save_models_index, save_store_index
from sldb.store.io.shards import shard_exists
from sldb.store.layout import sections_shard_path, semantic_shard_path
from sldb.store.section_rebuild import _extract_sections
from sldb.store.semantic_tags import collect_document_semantic_tags


def _write_model(project: Path) -> str:
    package = project / "shardnotes"
    package.mkdir()
    (package / "__init__.py").write_text("", encoding="utf-8")
    (package / "models.py").write_text(
        "from pydantic import Field\n"
        "from sldb.models.structured_doc import StructuredNLDoc\n\n"
        "class Note(StructuredNLDoc):\n"
        "    __semantics__ = {'domain': ['notes']}\n"
        "    __template__ = '# ⸢rev•title⸥\\n\\n## Body\\n\\n⸢rev•body⸥'\n"
        "    title: str = Field(description='Title')\n"
        "    body: str = Field(description='Body')\n"
        "    semantic_tags: list[str] = Field(default_factory=list, description='Tags')\n",
        encoding="utf-8",
    )
    return "shardnotes.models:Note"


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
    doc = root / f"note-{i}.md"
    tag = "type.even" if i % 2 == 0 else "type.odd"
    payload = {"title": f"Note {i}", "body": f"Body of note {i}", "semantic_tags": [tag]}
    import json

    assert cli_main(["docs", "create", "--model", "Note", "-o", str(doc), "--name", f"note-{i}", json.dumps(payload), "--store", str(store), "--pythonpath", str(root)]) == 0


def _reference(root: Path, store: Path) -> tuple[dict[str, list[str]], dict[str, list[str]]]:
    """Every tracked Note's tags and section titles, extracted directly — no index, no cache."""
    note_type = resolve_model_ref("shardnotes.models:Note", str(root))
    idx = load_store_index(store)
    m_entry = next(m for m in idx.models if m.name == "Note")
    m_idx = load_models_index(root / m_entry.models_index)
    d_idx = load_documents_index(root / m_idx.documents_index)
    tags: dict[str, list[str]] = {}
    sections: dict[str, list[str]] = {}
    for doc in d_idx.documents:
        text = (root / doc.path).read_text(encoding="utf-8")
        tags[doc.name] = collect_document_semantic_tags(note_type, _payload_of(note_type, text))
        sections[doc.name] = [s["title"] for s in _extract_sections(text)]
    return tags, sections


def _payload_of(model_type, text: str) -> dict:
    from sldb.store.codec import default_codec

    return default_codec.extract(model_type, text)


def _composed(root: Path, store: Path) -> tuple[dict[str, list[str]], dict[str, list[str]]]:
    semantic = load_semantic_index(store)
    m_idx = load_models_index(root / next(m for m in load_store_index(store).models if m.name == "Note").models_index)
    sections_idx = load_sections_index(root / m_idx.sections_index) if m_idx.sections_index else None
    tags = {name: rec.tags for name, rec in semantic.documents.items()}
    secs = {ds.doc_name: [s.title for s in ds.sections] for ds in (sections_idx.documents if sections_idx else [])}
    return tags, secs


def test_shard_aggregate_equals_direct_extraction(tmp_path: Path):
    store, root = _store(tmp_path, 8)
    update_store(_Args(store, root))
    ref_tags, ref_secs = _reference(root, store)
    got_tags, got_secs = _composed(root, store)
    assert got_tags == ref_tags
    assert got_secs == ref_secs


def test_shard_aggregate_equals_direct_extraction_after_writes(tmp_path: Path):
    store, root = _store(tmp_path, 5)
    update_store(_Args(store, root))
    _create_doc(root, store, 5)  # add
    assert cli_main(["docs", "update", "note-1", '{"title": "Note 1", "body": "changed", "semantic_tags": ["type.odd"]}', "--store", str(store), "--pythonpath", str(root)]) == 0  # change
    assert cli_main(["docs", "untrack", "note-2", "--store", str(store), "--pythonpath", str(root)]) == 0  # untrack
    update_store(_Args(store, root))
    ref_tags, ref_secs = _reference(root, store)
    got_tags, got_secs = _composed(root, store)
    assert got_tags == ref_tags
    assert got_secs == ref_secs
    assert "note-2" not in got_tags and "note-2" not in got_secs


def test_untrack_deletes_the_shards_not_just_the_aggregate_entry(tmp_path: Path):
    store, root = _store(tmp_path, 3)
    update_store(_Args(store, root))
    sem, sec = semantic_shard_path(store, "Note", "note-1"), sections_shard_path(store, "Note", "note-1")
    assert shard_exists(sem)
    assert shard_exists(sec)
    assert cli_main(["docs", "untrack", "note-1", "--store", str(store), "--pythonpath", str(root)]) == 0
    update_store(_Args(store, root))
    assert not shard_exists(sem)
    assert not shard_exists(sec)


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
    ref_tags, ref_secs = _reference(root, store)

    _declare(store)
    _wipe_index(store)
    assert not shard_exists(semantic_shard_path(store, "Note", "note-0"))
    open_store(store)
    update_store(_Args(store, root))
    assert shard_exists(semantic_shard_path(store, "Note", "note-0"))
    assert shard_exists(sections_shard_path(store, "Note", "note-0"))
    got_tags, got_secs = _composed(root, store)
    assert got_tags == ref_tags
    assert got_secs == ref_secs


# -- merging two branches that touched .sldb/ (stores rebuild-index, stores merge-driver) --------


def test_rebuild_index_turns_a_stale_index_into_the_clean_one(tmp_path: Path):
    """After a merge the index may hold hashes neither branch's Markdown gives: rebuild-index
    recomputes every one of them from the sources."""
    store, root = _store(tmp_path, 3)
    update_store(_Args(store, root))
    _declare(store)
    model_file = root / next(m for m in load_store_index(store).models if m.name == "Note").models_index
    clean_model, clean_index = load_models_index(model_file), load_store_index(store)
    save_models_index(model_file, clean_model.model_copy(update={"roster_hash": "b" * 64, "documents_count": 9}))
    save_store_index(store, clean_index.model_copy(update={"store_hash": "c" * 64}))
    assert load_store_index(store).store_hash != clean_index.store_hash
    assert cli_main(["stores", "rebuild-index", "--store", str(store)]) == 0
    assert load_models_index(model_file).roster_hash == clean_model.roster_hash
    assert load_models_index(model_file).documents_count == 3
    assert load_store_index(store).store_hash == clean_index.store_hash


def test_merge_driver_joins_the_include_rules_of_store_yaml(tmp_path: Path):
    import yaml

    base = {"version": 1, "models": [{"name": "Note", "model_ref": "m:Note"}], "include": [{"model": "Note", "paths": ["n0.md"]}]}
    ours = {**base, "include": [{"model": "Note", "paths": ["n0.md", "b.md"]}]}
    theirs = {**base, "models": base["models"] + [{"name": "Atom", "model_ref": "m:Atom"}], "include": [{"model": "Note", "paths": ["n0.md", {"path": "a.md", "name": "a"}]}, {"model": "Atom", "glob": "atoms/*.md"}]}
    files = []
    for name, data in (("O", base), ("A", ours), ("B", theirs)):
        files.append(tmp_path / name)
        files[-1].write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")
    assert cli_main(["stores", "merge-driver", *map(str, files), ".sldb/store.yaml"]) == 0
    merged = yaml.safe_load(files[1].read_text(encoding="utf-8"))
    assert merged["include"] == [{"model": "Note", "paths": ["n0.md", "b.md", {"path": "a.md", "name": "a"}]}, {"model": "Atom", "glob": "atoms/*.md"}]
    assert [m["name"] for m in merged["models"]] == ["Note", "Atom"]
    assert cli_main(["stores", "merge-driver", *map(str, files), "docs/readme.md"]) == 1
