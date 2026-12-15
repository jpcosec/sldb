"""H11: `run_view` composes the edge index of the calling store alone unless the view can name a
linked store, and a composed index survives the process in the store's `.sldb_cache`."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

import sldb.api as api
from sldb.core.exceptions import SLDBStoreError
from sldb.store.edge_index import compose
from sldb.store.edge_index.compose import invalidate_composed_edge_indexes
from sldb.store.io import invalidate_index_cache
from sldb.store.io.shards import invalidate_shard_cache

MODULE = "sldb_h11_run_view_models"
MODELS = '''from pydantic import Field
from sldb.models.structured_doc import StructuredNLDoc


class Note(StructuredNLDoc):
    __template__ = "# ⸢rev•title⸥"
    title: str = Field(description="Title.")
'''


def view(name: str, select: dict) -> dict:
    return {"id": name, "name": name, "title": name, "sections": [{"key": "notes", "select": select, "fields": ["title"]}]}


def make_store(base: Path, name: str, py: str) -> tuple[Path, Path]:
    root = base / name
    root.mkdir()
    store = api.init_store(root).store_path
    for ref in (f"{MODULE}:Note", "sldb.models.notation_models:ViewDoc"):
        api.add_model(store, ref, py)
    return root, store


def note(root: Path, store: Path, py: str, name: str, title: str) -> None:
    api.create_document(store, "Note", root / f"{name}.md", {"title": title}, name, py)


@pytest.fixture
def linked(tmp_path: Path):
    (tmp_path / f"{MODULE}.py").write_text(MODELS, encoding="utf-8")
    sys.path.insert(0, str(tmp_path))
    try:
        py = str(tmp_path)
        (a_root, a), (b_root, b) = make_store(tmp_path, "A", py), make_store(tmp_path, "B", py)
        note(a_root, a, py, "a1", "from A")
        note(b_root, b, py, "b1", "from B")
        for name, select in (("local", {"model": "Note"}), ("wide", {"model": "Note", "include_linked": True}), ("byref", {"prefix": "B:b"})):
            api.create_document(a, "ViewDoc", a_root / f"{name}.md", view(name, select), name, py)
        api.link_store(a, b, name="B")
        yield a, lambda title: note(b_root, b, py, "b2", title)
    finally:
        sys.path.remove(str(tmp_path))
        sys.modules.pop(MODULE, None)


def reads(monkeypatch, name: str, store: Path) -> tuple[list[bool], dict]:
    seen: list[bool] = []
    run = sys.modules["sldb.views.view_reading"]
    original = run.load_edge_index
    monkeypatch.setattr(run, "load_edge_index", lambda s, include_linked=True, **k: seen.append(include_linked) or original(s, include_linked=include_linked, **k))
    return seen, api.run_view(store, name)


def test_a_view_that_names_no_link_reads_only_the_calling_store(linked, monkeypatch) -> None:
    a, _ = linked
    seen, result = reads(monkeypatch, "local", a)
    assert seen == [False]
    assert [r["export_id"] for r in result["sections"]["notes"]["rows"]] == ["Note:a1"]


@pytest.mark.parametrize("name", ["wide", "byref"])
def test_a_view_that_can_name_a_link_reads_the_linked_stores(linked, monkeypatch, name: str) -> None:
    a, _ = linked
    seen, _ = reads(monkeypatch, name, a)
    assert seen == [False, True]


def test_the_revision_follows_a_linked_store_only_for_a_view_that_selects_it(linked) -> None:
    a, add_b_note = linked
    before = {n: api.run_view(a, n)["revision"] for n in ("local", "wide")}
    add_b_note("new in B")
    after = {n: api.run_view(a, n) for n in ("local", "wide")}
    assert after["local"]["revision"] == before["local"]
    assert after["wide"]["revision"] != before["wide"]
    assert "B:Note:b2" in [r["export_id"] for r in after["wide"]["sections"]["notes"]["rows"]]


def forget_process() -> None:
    invalidate_composed_edge_indexes()
    invalidate_shard_cache()


def test_a_new_process_recomposes_the_same_view_and_a_moved_store_changes_it(linked, monkeypatch) -> None:
    a, add_b_note = linked
    first = api.run_view(a, "local")
    composed = []
    original = compose.LayeredComposition.compose
    monkeypatch.setattr(compose.LayeredComposition, "compose", lambda *args: composed.append(1) or original(*args))
    forget_process()
    assert api.run_view(a, "local") == first and composed  # nothing composed on disk: a new process composes again
    before = len(composed)
    add_b_note("moves B")
    forget_process()
    wide = api.run_view(a, "wide")
    assert wide["sections"] and len(composed) > before


def test_run_view_on_an_unbuilt_store_says_to_build_it_instead_of_unknown_view(linked) -> None:
    from sldb.stores.store_skeleton import write_empty_store

    a, _ = linked
    write_empty_store(a)  # declared with models, but its index holds none: `store/unbuilt`
    invalidate_index_cache()
    forget_process()
    with pytest.raises(SLDBStoreError, match=r"store index not built: run `sldb stores build`"):
        api.run_view(a, "local")


def test_the_revision_is_the_same_in_the_writing_process_and_in_a_new_one(linked) -> None:
    a, _ = linked
    written = api.run_view(a, "local")["revision"]
    code = (
        f"import sys; sys.path.insert(0, {str(a.parent.parent)!r}); "
        f"import sldb.api as api; print(api.run_view({str(a)!r}, 'local')['revision'])"
    )
    fresh = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, check=True, cwd=str(a.parent.parent))
    assert fresh.stdout.strip() == written


def test_a_view_read_inside_a_failed_transaction_leaves_no_composed_file_and_rolls_back(linked) -> None:
    from sldb.store.layout import cache_dir

    a, _ = linked
    forget_process()
    composed = cache_dir(a) / "composed"
    for stale in composed.glob("*.json"):
        stale.unlink()
    with pytest.raises(RuntimeError, match="boom"):
        with api.transaction(a) as tx:
            assert api.run_view(a, "local")["sections"]["notes"]["rows"]
            tx.write_file("scratch.txt", b"x")
            raise RuntimeError("boom")
    assert not list(composed.glob("*.json"))
    assert api.run_view(a, "local")["sections"]
    assert not list(composed.glob("*.json"))  # nothing composed is kept on disk, inside a transaction or not
