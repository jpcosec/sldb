"""The derived index in SQLite (2026-12-07): `.sldb/core/index.sqlite` behind
`sldb.store.io`, rebuilt from the Markdown and `store.yaml`, never versioned (`.sldb/core/` is
ignored by git).

What it promises, each through the API and never by reading the database by hand except for
the section level, which has no other reader yet:

- no YAML index is written under `.sldb/core/`: the database is the only file there;
- a write is one transaction: a failure inside the store lock leaves no row behind;
- a Markdown file edited behind sldb's back is re-indexed on the next read;
- a changed section moves its own hash and the document root, not its siblings';
- a store whose index is gone, written under another schema version, or that only has the
  old YAML `.sldb/core/`, is built from the sources on its next open, and the YAML is not trusted.
"""

from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

from sldb.api import open_store
from sldb.cli import main as cli_main
from sldb.store.hashing import hash_text
from sldb.store.io import index_db, index_documents, load_documents_index, load_models_index, load_store_index, store_lock
from sldb.store.io.shards import save_document_shard
from sldb.store.layout import documents_shard_path
from sldb.store.models import DocumentEntry


def _write_model(project: Path) -> str:
    package = project / "sqlnotes"
    package.mkdir()
    (package / "__init__.py").write_text("", encoding="utf-8")
    (package / "models.py").write_text(
        "from pydantic import Field\n"
        "from sldb.models.structured_doc import StructuredNLDoc\n\n"
        "class Note(StructuredNLDoc):\n"
        "    __template__ = '# ⸢rev•title⸥\\n\\n## Body\\n\\n⸢rev•body⸥\\n\\n## Tail\\n\\n⸢rev•tail⸥'\n"
        "    title: str = Field(description='Title')\n"
        "    body: str = Field(description='Body')\n"
        "    tail: str = Field(description='Tail')\n",
        encoding="utf-8",
    )
    return "sqlnotes.models:Note"


@pytest.fixture
def store(tmp_path: Path) -> Path:
    model_ref = _write_model(tmp_path)
    store = tmp_path / ".sldb"
    assert cli_main(["stores", "init", "--path", str(tmp_path)]) == 0
    assert cli_main(["models", "add", model_ref, "--store", str(store), "--pythonpath", str(tmp_path)]) == 0
    for i in range(3):
        payload = {"title": f"Note {i}", "body": f"Body {i}", "tail": f"Tail {i}"}
        assert cli_main(["docs", "create", "--model", "Note", "-o", str(tmp_path / f"note-{i}.md"), "--name", f"note-{i}",
                         json.dumps(payload), "--store", str(store), "--pythonpath", str(tmp_path)]) == 0
    return store


def _entry(store: Path, name: str) -> DocumentEntry:
    root = store.parent
    m_entry = next(m for m in load_store_index(store).models if m.name == "Note")
    d_idx = load_documents_index(root / load_models_index(root / m_entry.models_index).documents_index)
    return next(d for d in d_idx.documents if d.name == name)


def _declare(store: Path) -> None:
    """The store's `store.yaml`, as `stores declare` writes it: the sources the index is built from."""
    from sldb.stores.apply_declaration import DeclaredStore

    declared = DeclaredStore.at(store)
    declared.save_declaration(declared.declare())


def _wipe_index(store: Path) -> None:
    from sldb.ports.sqlite import forget

    forget(index_db.db_path_of(store))
    for path in (store / "core").glob(index_db.DB_NAME + "*"):
        path.unlink()
    shutil.rmtree(store.parent / ".sldb_cache", ignore_errors=True)


def test_opening_a_database_in_an_existing_directory_does_not_mkdir(tmp_path: Path, monkeypatch):
    from sldb.ports.sqlite_database import Database

    db_path = tmp_path / "core" / index_db.DB_NAME
    db_path.parent.mkdir(parents=True)
    calls: list[Path] = []
    original_mkdir = Path.mkdir

    def spy(self: Path, *args, **kwargs):
        calls.append(self)
        return original_mkdir(self, *args, **kwargs)

    monkeypatch.setattr(Path, "mkdir", spy)
    Database(db_path, index_db.SCHEMA).close()
    assert db_path.parent not in calls


def test_the_index_is_one_database_and_no_yaml(store: Path):
    assert index_db.db_path_of(store).is_file()
    assert not list((store / "core").rglob("*.yaml"))
    assert not (store.parent / ".sldb_cache" / "sections").exists()
    assert {e.name for e in load_documents_index(store.parent / ".sldb/core/documents/Note.yaml").documents} == {"note-0", "note-1", "note-2"}


def test_a_failed_write_leaves_no_row_behind(store: Path):
    before = load_store_index(store).store_hash
    with pytest.raises(RuntimeError), store_lock(store):
        save_document_shard(documents_shard_path(store, "Note", "ghost"), DocumentEntry(name="ghost", path="ghost.md"))
        raise RuntimeError("half way")
    assert "ghost" not in {e.name for e in load_documents_index(store.parent / ".sldb/core/documents/Note.yaml").documents}
    assert load_store_index(store).store_hash == before


def test_a_hand_edit_is_reindexed_on_the_next_read(store: Path):
    path = store.parent / "note-1.md"
    before = _entry(store, "note-1").source_hash
    path.write_text(path.read_text(encoding="utf-8").replace("Body 1", "Body edited by hand"), encoding="utf-8")
    open_store(store)
    after = _entry(store, "note-1")
    assert after.source_hash != before
    assert after.source_hash == hash_text(path.read_text(encoding="utf-8"))


def test_a_changed_section_moves_its_own_hash_and_the_root_only(store: Path):
    path = store.parent / "note-2.md"
    sections_before = dict(index_documents.section_hashes(store, "Note", "note-2"))
    root_before = index_documents.document_root(store, "Note", "note-2")
    assert root_before and len(sections_before) >= 2
    path.write_text(path.read_text(encoding="utf-8").replace("Tail 2", "Tail changed"), encoding="utf-8")
    open_store(store)
    sections_after = dict(index_documents.section_hashes(store, "Note", "note-2"))
    moved = {p for p in sections_after if sections_after[p] != sections_before.get(p)}
    assert any(p.endswith("tail") for p in moved)
    assert not any(p.endswith("body") for p in moved)
    assert index_documents.document_root(store, "Note", "note-2") != root_before
    assert index_documents.document_root(store, "Note", "note-0") and dict(index_documents.section_hashes(store, "Note", "note-0"))


def test_a_lost_index_is_built_again_from_the_sources(store: Path):
    hashes = {n: _entry(store, n).source_hash for n in ("note-0", "note-1", "note-2")}
    root_hash = load_store_index(store).store_hash
    _declare(store)
    _wipe_index(store)
    open_store(store)
    assert {n: _entry(store, n).source_hash for n in hashes} == hashes
    assert load_store_index(store).store_hash == root_hash


def test_an_index_of_another_schema_version_is_dropped_and_built_again(store: Path):
    """The index is derived: one stamped with another `SCHEMA_VERSION` is never migrated; the
    next open deletes it and builds it from `store.yaml` and the Markdown, with the same result."""
    from sldb.ports.sqlite import forget

    hashes = {n: _entry(store, n).source_hash for n in ("note-0", "note-1", "note-2")}
    rows = index_documents.contents(store)
    _declare(store)
    index_db.db_of(store).write("INSERT OR REPLACE INTO meta VALUES ('schema', ?)", ("0-old",))
    index_db.db_of(store).write("INSERT OR REPLACE INTO meta VALUES ('stale-marker', 'from the old index')")
    forget(index_db.db_path_of(store))  # a new process: the next open reads the file's stamp
    open_store(store)
    db = index_db.db_of(store)
    assert db.one("SELECT value FROM meta WHERE key='schema'")[0] == index_db.SCHEMA_VERSION
    assert db.one("SELECT value FROM meta WHERE key='stale-marker'") is None
    assert {n: _entry(store, n).source_hash for n in hashes} == hashes
    assert index_documents.contents(store) == rows


def test_a_garbage_index_is_moved_aside_rebuilt_on_open_and_accepts_writes(store: Path, capsys):
    """The index is derived: garbage bytes where `.sldb/core/index.sqlite` was are not a
    fatal `file is not a database` at open. The file is moved aside, the warning goes to
    stderr, a read rebuilds the same index from `store.yaml` and the Markdown, and a
    write right after works on the healed index."""
    from sldb.ports.sqlite import forget

    hashes = {n: _entry(store, n).source_hash for n in ("note-0", "note-1", "note-2")}
    rows = index_documents.contents(store)
    _declare(store)
    db_path = index_db.db_path_of(store)
    forget(db_path)
    db_path.write_bytes(b"esto no es una base sqlite de verdad" * 10)
    open_store(store)  # a read heals and rebuilds it, with no retry by the caller
    assert {n: _entry(store, n).source_hash for n in hashes} == hashes
    assert index_documents.contents(store) == rows
    assert index_db.db_of(store).one("SELECT value FROM meta WHERE key='schema'")[0] == index_db.SCHEMA_VERSION
    backups = list((store / "core").glob(index_db.DB_NAME + ".corrupt-*"))
    assert len(backups) == 1 and backups[0].read_bytes() == b"esto no es una base sqlite de verdad" * 10
    assert "moved aside" in capsys.readouterr().err
    payload = {"title": "Note 3", "body": "Body 3", "tail": "Tail 3"}
    assert cli_main(["docs", "create", "--model", "Note", "-o", str(store.parent / "note-3.md"), "--name", "note-3",
                     json.dumps(payload), "--store", str(store), "--pythonpath", str(store.parent)]) == 0
    assert _entry(store, "note-3").name == "note-3"


def test_a_truncated_index_is_moved_aside_and_rebuilt_on_open(store: Path, capsys):
    """A valid header over missing pages (`database disk image is malformed`) heals the
    same way: detected at open (opening or `PRAGMA quick_check`), moved aside, rebuilt."""
    from sldb.ports.sqlite import forget

    hashes = {n: _entry(store, n).source_hash for n in ("note-0", "note-1", "note-2")}
    _declare(store)
    db_path = index_db.db_path_of(store)
    index_db.db_of(store).rows("PRAGMA wal_checkpoint(TRUNCATE)")
    forget(db_path)
    data = db_path.read_bytes()
    assert len(data) > 8192
    db_path.write_bytes(data[:8192])
    for name in (db_path.name + "-wal", db_path.name + "-shm"):
        db_path.with_name(name).unlink(missing_ok=True)
    open_store(store)
    assert {n: _entry(store, n).source_hash for n in hashes} == hashes
    assert len(list((store / "core").glob(index_db.DB_NAME + ".corrupt-*"))) == 1
    assert "moved aside" in capsys.readouterr().err


def test_an_old_yaml_core_is_not_trusted(store: Path):
    """A store from before SQLite: the junk in `.sldb/core/` is ignored, the Markdown wins."""
    hashes = {n: _entry(store, n).source_hash for n in ("note-0", "note-1", "note-2")}
    _declare(store)
    _wipe_index(store)
    junk = store / "core" / "documents" / "Note"
    junk.mkdir(parents=True)
    (store / "core" / "store_index.yaml").write_text("store_hash: junk\nmodels: []\n", encoding="utf-8")
    (junk / "note-0.yaml").write_text("name: note-0\npath: note-0.md\nsource_hash: junk\n", encoding="utf-8")
    open_store(store)
    assert {n: _entry(store, n).source_hash for n in hashes} == hashes
    assert load_store_index(store).store_hash != "junk"


def test_processes_that_find_no_index_at_once_build_it_once(store: Path):
    """A fresh clone opened by several processes at the same moment (a test run with workers,
    two terminals): each one that finds no index builds it, under the store lock, asking again
    inside; every process reads the whole store, none an index another one was refilling."""
    import os
    import subprocess
    import sys

    shutil.rmtree(store / "core")
    project = store.parent
    script = (
        "from pathlib import Path\n"
        "import sldb.stores.index_build\n"
        "from sldb.store.io import load_store_index\n"
        f"print(len(load_store_index(Path({str(store)!r})).models))\n"
    )
    env = {**os.environ, "PYTHONPATH": os.pathsep.join([os.pathsep.join([str(Path(__file__).resolve().parents[4] / "components"), str(Path(__file__).resolve().parents[4] / "bases")]), str(project)])}
    import time

    # Held while the processes start, so they all reach the empty index together.
    with store_lock(store, wait=True):
        runs = [subprocess.Popen([sys.executable, "-c", script], cwd=project, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) for _ in range(6)]
        time.sleep(1.5)
    outputs = [run.communicate(timeout=120) for run in runs]
    assert [run.returncode for run in runs] == [0] * 6, [err for _, err in outputs]
    assert [out.strip() for out, _ in outputs] == ["1"] * 6
    assert [m.name for m in load_store_index(store).models] == ["Note"]
