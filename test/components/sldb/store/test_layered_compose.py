"""The edge index kept between compositions (`layered_compose`) equals the one composed from
scratch after every kind of write: create, update, delete, move, untrack and track, in the
calling store and in a store it links. Nodes, edges in order, problems, stale, unresolved
references, payload fields and the adjacency each node's edges are read through all match, so
the rules read exactly what a full composition gives them."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

import sldb.api as api
from sldb.stores.documents.move_document import move_document
from sldb.stores.edge_reading import model_type_of
from sldb.ports.command_scope import command_scope
from sldb.store import documents_hash
from sldb.store.edge_index.compose import compose_edge_index, compose_from_scratch, invalidate_composed_edge_indexes
from sldb.store.edge_index.edge_index import EdgeIndex
from sldb.store.edge_index.edge_maps import adjacency
from sldb.store.edge_index.federation import federated_stores

MODULE = "sldb_layered_compose_models"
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


class Review(StructuredNLDoc):
    __doc_anchors__ = ["subject"]
    __template__ = "---\\nsubject: ⸢rev•subject⸥\\n---\\n\\n# ⸢rev•title⸥"
    title: str = Field(description="Title.")
    subject: str = Field(default="", description="The reviewed document.")


class BoardDoc(StructuredNLDoc):
    __compositions__ = {"cards": {"source_field": "tasks", "model": "sldb_layered_compose_models:TaskDoc", "template": "- {title} [{status}]"}}
    __template__ = "# ⸢rev•title⸥\\n\\n## Tasks\\n\\n- ⸢rev,list•tasks⸥\\n\\n## Cards\\n\\n⸢render•cards⸥"
    title: str = Field(description="Title.")
    tasks: list[str] = Field(default_factory=list, description="Task paths.")


class NoteDoc(StructuredNLDoc):
    __template__ = "# ⸢rev•title⸥\\n\\n⸢rev•body⸥"
    title: str = Field(description="Title.")
    body: str = Field(default="", description="Body.")
'''


class Desk:
    """A store `a` (tasks, reviews, a board) linking a store `b` (notes, tasks)."""

    def __init__(self, base: Path) -> None:
        self.py = str(base)
        self.a_root, self.b_root = base / "a", base / "b"
        self.a = self._store(self.a_root, ["TaskDoc", "Review", "BoardDoc"])
        self.b = self._store(self.b_root, ["NoteDoc", "TaskDoc"])
        api.link_store(self.a, self.b, "b")

    def _store(self, root: Path, models: list[str]) -> Path:
        root.mkdir()
        store = api.init_store(root).store_path
        for model in models:
            api.add_model(store, f"{MODULE}:{model}", self.py)
        return store

    def create(self, store: Path, model: str, name: str, payload: dict, folder: str = "") -> None:
        root = store.parent
        (root / folder).mkdir(parents=True, exist_ok=True)
        api.create_document(store, model, root / folder / f"{name}.md", payload, name, self.py)

    def save(self, store: Path, model: str, name: str, payload: dict) -> None:
        api.save_document_payload(store, model, name, payload, self.py)


@pytest.fixture
def desk(tmp_path: Path):
    (tmp_path / f"{MODULE}.py").write_text(MODELS, encoding="utf-8")
    sys.path.insert(0, str(tmp_path))
    invalidate_composed_edge_indexes()
    try:
        yield Desk(tmp_path)
    finally:
        sys.path.remove(str(tmp_path))
        sys.modules.pop(MODULE, None)
        invalidate_composed_edge_indexes()


def _kept(store: Path, linked: bool) -> EdgeIndex:
    """The index as a long-lived process reads it: kept, and brought current by what moved."""
    with command_scope():
        return compose_edge_index(store, linked, (), model_type_of)


def _from_scratch(store: Path, linked: bool) -> EdgeIndex:
    stores = federated_stores(store, linked)
    for path, _ in stores:
        documents_hash.new_operation(path)
    return compose_from_scratch(stores, frozenset(), model_type_of)


def assert_same(store: Path) -> None:
    for linked in (False, True):
        kept, expected = _kept(store, linked), _from_scratch(store.resolve(), linked)
        for field in EdgeIndex.model_fields:
            if field == "stale":  # the kept index adds what live_stale finds; there is none here
                continue
            assert getattr(kept, field) == getattr(expected, field), (linked, field)
        assert list(kept.nodes) == list(expected.nodes), linked
        out, into = adjacency(expected.edges)
        assert {n: kept.edges_from(n) for n in kept.nodes} == {n: out.get(n, []) for n in expected.nodes}, linked
        assert {n: kept.edges_to(n) for n in kept.nodes} == {n: into.get(n, []) for n in expected.nodes}, linked
        assert kept.stale == expected.stale == [], linked


def test_the_kept_index_equals_a_full_composition_after_every_write(desk: Desk) -> None:
    a, b = desk.a, desk.b
    assert_same(a)
    desk.create(a, "TaskDoc", "t1", {"title": "one", "status": "open"}, "tasks")
    desk.create(a, "TaskDoc", "t2", {"title": "two", "status": "open", "depends_on": ["t1"]}, "tasks")
    desk.create(a, "TaskDoc", "t3", {"title": "three", "status": "open", "depends_on": ["t2", "ghost"]}, "tasks")
    assert_same(a)
    desk.create(a, "BoardDoc", "board", {"title": "Board", "tasks": ["tasks/t1.md", "tasks/t2.md", "tasks/missing.md"]})
    desk.create(a, "Review", "r1", {"title": "r1", "subject": "doc:TaskDoc:t1"})
    assert_same(a)
    desk.save(a, "TaskDoc", "t1", {"title": "one, renamed", "status": "done"})  # moves the review's anchor
    assert_same(a)
    desk.create(a, "TaskDoc", "missing", {"title": "now there"}, "tasks")  # a path the board named starts to be owned
    assert_same(a)
    api.add_model(a, f"{MODULE}:NoteDoc", desk.py)
    assert_same(a)
    desk.create(b, "NoteDoc", "n1", {"title": "note", "body": "x"})
    desk.create(b, "TaskDoc", "bt", {"title": "linked task", "status": "open"})
    assert_same(a)
    desk.save(b, "NoteDoc", "n1", {"title": "note, edited", "body": "y"})
    assert_same(a)
    api.delete_document(a, "t2", desk.py)  # t3's reference dangles, the board's card goes
    assert_same(a)
    move_document(a, "t1", desk.a_root / "done" / "t1.md", desk.py)  # the board's path no longer owns
    assert_same(a)
    api.untrack_document(a, "t3", desk.py)
    assert_same(a)
    api.track_document_file(a, "TaskDoc", desk.a_root / "tasks" / "t3.md", "t3", desk.py)
    assert_same(a)
    desk.create(a, "TaskDoc", "t2", {"title": "two again", "status": "open"}, "tasks")  # t3's reference holds again
    desk.save(a, "BoardDoc", "board", {"title": "Board", "tasks": ["done/t1.md", "tasks/t2.md"]})
    assert_same(a)
    api.delete_document(b, "n1", desk.py)
    api.delete_document(a, "r1", desk.py)
    assert_same(a)


def test_a_write_to_the_calling_store_does_not_read_a_linked_store_again(desk: Desk) -> None:
    from sldb.store.edge_index.layered_compose import _LAYERS

    desk.create(desk.b, "NoteDoc", "n1", {"title": "note"})
    _kept(desk.a, True)
    linked = next(layer for layer in _LAYERS.values() if layer.name == "b")
    version = linked.version
    desk.create(desk.a, "TaskDoc", "t1", {"title": "one"})
    _kept(desk.a, True)
    assert linked.version == version
    desk.save(desk.b, "NoteDoc", "n1", {"title": "note, edited"})
    _kept(desk.a, True)
    assert linked.version == version + 1


def test_a_linked_file_edited_behind_sldb_is_stale_in_one_copy_shared_by_every_read(desk: Desk) -> None:
    """The kept index plus what `live_stale` finds is handed out as one copy while neither moves,
    so a reader that memoizes on the index it got (a rule graph) keeps its work between reads."""
    desk.create(desk.b, "NoteDoc", "n1", {"title": "N1", "body": "first"})
    note = desk.b_root / "n1.md"
    note.write_text(note.read_text(encoding="utf-8").replace("first", "edited by hand"), encoding="utf-8")
    first, second = _kept(desk.a, True), _kept(desk.a, True)
    assert "b:NoteDoc:n1" in first.stale
    assert first is second
