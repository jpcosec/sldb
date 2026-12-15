"""The candidate rows of `select_documents` are recomposed in memory, never kept on disk:
a read writes nothing, a legacy `document_rows/` file is ignored (and swept by a build), and
a written or tracked document is seen at the next call."""

from __future__ import annotations

import json
import os
from pathlib import Path

from sldb.api import select_documents, track_document_file
from sldb.store.layout import cache_dir
from test_select_documents import store  # noqa: F401  (the fixture)
from test_doc_anchors import world as anchors_world  # noqa: F401  (the fixture)
from test_views import world  # noqa: F401  (the fixture)


def _rows(store_path: Path) -> list[dict]:
    return select_documents(store_path, {"include_linked": True})


def _legacy_file(store_path: Path, text: str = "[]") -> Path:
    rows_dir = cache_dir(store_path) / "document_rows"
    rows_dir.mkdir(parents=True, exist_ok=True)
    saved = rows_dir / "legacy.json"
    saved.write_text(text, encoding="utf-8")
    return saved


def test_reading_the_rows_writes_no_document_rows_file(store: Path) -> None:
    first = _rows(store)
    assert _rows(store) == first
    assert not (cache_dir(store) / "document_rows").exists()


def test_a_legacy_document_rows_file_is_ignored_not_trusted(store: Path) -> None:
    first = _rows(store)
    for text in ("{not json", json.dumps({"key": {}, "rows": []}), json.dumps({"key": 1, "rows": "x"})):
        saved = _legacy_file(store, text)
        assert _rows(store) == first
        assert saved.read_text(encoding="utf-8") == text  # a read does not rewrite or sweep it


def test_a_tracked_document_is_seen_by_the_next_call(store: Path) -> None:
    before = _rows(store)
    root = store.parent
    (root / "later.md").write_text((root / "task-a.md").read_text(encoding="utf-8"), encoding="utf-8")
    track_document_file(store, "BaseDoc", root / "later.md", "later", str(root.parent))
    after = _rows(store)
    assert len(after) == len(before) + 1
    assert "BaseDoc:later" in [row["export_id"] for row in after]


def test_a_view_gives_the_same_result_and_revision_with_and_without_the_file(world) -> None:  # noqa: F811
    import sldb.api as api

    first = api.run_view(world.store, "tablero")
    assert not (cache_dir(world.store) / "document_rows").exists()
    _legacy_file(world.store, json.dumps({"key": {}, "rows": []}))  # a legacy file is never trusted
    assert api.run_view(world.store, "tablero") == first
    _legacy_file(world.store).unlink()
    assert api.run_view(world.store, "tablero") == first
    world.save("Item", "i4", {"title": "I4", "status": "open", "owner": "ana", "stage": "Stage:open", "depends_on": []})
    assert api.run_view(world.store, "tablero")["revision"] != first["revision"]


def _stamps(store_path: Path) -> dict[Path, tuple[int, int]]:
    """The times of the index (the SQLite database, its WAL and shared memory, and the directory
    holding them): every file a key could stat to see a write."""
    from sldb.store.io import index_db

    db = index_db.db_path_of(store_path)
    found = {db.parent: (db.parent.stat().st_atime_ns, db.parent.stat().st_mtime_ns)}
    for path in db.parent.glob(f"{db.name}*"):
        found[path] = (path.stat().st_atime_ns, path.stat().st_mtime_ns)
    assert db in found
    return found


def test_a_rewrite_in_place_inside_one_clock_tick_is_seen_by_the_next_process(anchors_world) -> None:
    """An in-place rewrite (a verdict written on a receipt) moves no directory the keys look at when
    the clock did not move: the caches must still see the new field in a process that did not write it."""
    import subprocess
    import sys

    from test_doc_anchors import ACCEPTED

    _root = Path(__file__).resolve().parents[5]
    own_src = os.pathsep.join([str(_root / "components"), str(_root / "bases")])  # the sldb under test, not an editable install of another checkout
    code = ("import os, sys, json; sys.path[:0] = [sys.argv[2], *sys.argv[4].split(os.pathsep)]; from sldb.api import select_documents\n"
            "print(json.dumps([r['export_id'] for r in select_documents(sys.argv[1], {'model': 'TaskDoc', 'where': sys.argv[3]})]))")

    def read() -> list[str]:
        out = subprocess.run([sys.executable, "-c", code, str(anchors_world.store), anchors_world.py, ACCEPTED, own_src], capture_output=True, text=True, check=True)
        return json.loads(out.stdout)

    anchors_world.create("Review", "r1", {"title": "r", "subject": "doc:TaskDoc:b", "verdict": "pending"})
    assert read() == []
    before = _stamps(anchors_world.store)
    anchors_world.save("Review", "r1", {"title": "r", "subject": "doc:TaskDoc:b", "verdict": "accepted"})
    for path, (atime, mtime) in before.items():  # the clock did not move
        os.utime(path, ns=(atime, mtime))
    assert read() == ["TaskDoc:b"]


def _seed_legacy_caches(store_path: Path) -> Path:
    cache = cache_dir(store_path)
    _legacy_file(store_path)
    (cache / "composed").mkdir(parents=True, exist_ok=True)
    (cache / "composed" / "old.json").write_text("{}", encoding="utf-8")
    (cache / "documents_dirty.json").write_text("{}", encoding="utf-8")  # from before the dirty sets moved to SQLite
    return cache


def _build(store_path: Path) -> None:
    from sldb.api import build_store
    from sldb.stores.declare_store import declare_store
    from sldb.stores.store_declaration import save_declaration

    save_declaration(store_path, declare_store(store_path, store_path.parent))
    build_store(store_path)


def test_a_store_build_leaves_no_disk_cache_of_the_old_state(store: Path) -> None:
    _rows(store)
    cache = _seed_legacy_caches(store)
    _build(store)
    assert not (cache / "composed").exists()
    assert not (cache / "document_rows").exists()
    assert not (cache / "documents_dirty.json").exists()
    assert _rows(store)  # the next read recomposes in memory...
    assert not (cache / "document_rows").exists()  # ...and writes nothing back


def test_after_init_build_and_run_view_the_cache_holds_only_locks(world) -> None:  # noqa: F811
    import sldb.api as api

    _seed_legacy_caches(world.store)
    _build(world.store)
    assert api.run_view(world.store, "tablero")["sections"]
    cache = cache_dir(world.store)
    assert {path.name for path in cache.iterdir()} == {"locks"}
