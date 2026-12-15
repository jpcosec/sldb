"""H9: a ViewDoc tracked by a linked store (DA4: deskops' views ship only in its package store).

Store A links to B; the view `board` lives only in B. `run_view(A, "board")` finds it, reads
its file from B's root (through the read guard) and evaluates it over A's documents."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

import sldb.api as api
from sldb.core.exceptions import SLDBDocumentTargetError

MODULE = "sldb_h9_linked_view_models"
MODELS = '''from pydantic import BaseModel, Field
from sldb.models.structured_doc import StructuredNLDoc


class Note(StructuredNLDoc):
    __template__ = "# ⸢rev•title⸥"
    title: str = Field(description="Title.")


class Phase(BaseModel):
    name: str = Field(description="Phase name.")
    state: str = Field(description="Phase state.")


class Board(StructuredNLDoc):
    __template__ = "# ⸢rev•title⸥\\n\\n⸢rev,table[name,state]•phases⸥"
    title: str = Field(description="Title.")
    phases: list[Phase] = Field(default_factory=list, description="Phases, nested models.")
'''


def board(key: str, title: str = "Board") -> dict:
    return {"id": "board", "name": "board", "title": title, "sections": [{"key": key, "select": {"model": "Note"}, "fields": ["title"]}]}


class Store:
    def __init__(self, base: Path, name: str, py: str) -> None:
        self.root, self.py = base / name, py
        self.root.mkdir()
        self.store = api.init_store(self.root).store_path
        for ref in (f"{MODULE}:Note", f"{MODULE}:Board", "sldb.models.notation_models:ViewDoc"):
            api.add_model(self.store, ref, py)

    def doc(self, model: str, name: str, payload: dict) -> Path:
        path = self.root / model.lower() / f"{name}.md"
        api.create_document(self.store, model, path, payload, name, self.py)
        return path

    def link(self, other: "Store", name: str) -> None:
        api.link_store(self.store, other.store, name=name)


@pytest.fixture
def stores(tmp_path: Path):
    (tmp_path / f"{MODULE}.py").write_text(MODELS, encoding="utf-8")
    sys.path.insert(0, str(tmp_path))
    try:
        a, b = Store(tmp_path, "A", str(tmp_path)), Store(tmp_path, "B", str(tmp_path))
        a.doc("Note", "a1", {"title": "from A"})
        b.doc("Note", "b1", {"title": "from B"})
        b.doc("ViewDoc", "board", board("notes"))
        a.link(b, "B")
        yield a, b
    finally:
        sys.path.remove(str(tmp_path))
        sys.modules.pop(MODULE, None)


def test_a_view_only_in_the_linked_store_is_found_and_evaluated_over_the_calling_store(stores) -> None:
    a, _ = stores
    (a.root / "viewdoc").mkdir()
    (a.root / "viewdoc" / "board.md").write_text("# not the view: B's root is read, not A's\n", encoding="utf-8")
    result = api.run_view(a.store, "board")
    assert result["view"] == "board"
    assert [(r["export_id"], r["fields"]) for r in result["sections"]["notes"]["rows"]] == [("Note:a1", {"title": "from A"})]
    assert api.run_view(a.store, "B:board")["revision"] == result["revision"]


def test_list_views_lists_the_linked_view(stores) -> None:
    a, _ = stores
    assert api.list_views(a.store) == [{"name": "board", "title": "Board", "params": [], "sections": ["notes"]}]


def test_two_linked_views_with_one_name_are_ambiguous_and_listed_qualified(stores, tmp_path: Path) -> None:
    a, _ = stores
    c = Store(tmp_path, "C", str(tmp_path))
    c.doc("ViewDoc", "board", board("other"))
    a.link(c, "C")
    with pytest.raises(SLDBDocumentTargetError) as caught:
        api.run_view(a.store, "board")
    assert str(caught.value) == "Ambiguous view: board (linked in B, C)"
    assert [v["name"] for v in api.list_views(a.store)] == ["B:board", "C:board"]
    assert list(api.run_view(a.store, "C:board")["sections"]) == ["other"]


def test_a_local_view_wins_over_a_linked_one(stores) -> None:
    a, _ = stores
    a.doc("ViewDoc", "board", board("mine", "Mine"))
    assert list(api.run_view(a.store, "board")["sections"]) == ["mine"]
    assert list(api.run_view(a.store, "B:board")["sections"]) == ["notes"]
    assert [(v["name"], v["title"]) for v in api.list_views(a.store)] == [("B:board", "Board"), ("board", "Mine")]


def test_the_revision_moves_when_the_linked_view_changes(stores) -> None:
    a, b = stores
    before = api.run_view(a.store, "board")["revision"]
    api.save_document_payload(b.store, "ViewDoc", "board", board("notes", "Board v2"), b.py)
    assert api.run_view(a.store, "board")["revision"] != before


def test_a_linked_view_file_swapped_for_a_symlink_out_of_its_root_is_not_read(stores, tmp_path: Path) -> None:
    a, b = stores
    path = b.root / "viewdoc" / "board.md"
    outside = tmp_path / "outside.md"
    outside.write_bytes(path.read_bytes())
    path.unlink()
    path.symlink_to(outside)
    with pytest.raises(SLDBDocumentTargetError, match="outside-root"):
        api.run_view(a.store, "board")


def test_list_views_never_composes_the_federated_index(stores, monkeypatch) -> None:
    a, _ = stores
    a.doc("ViewDoc", "mine", board("mine", "Mine"))

    def refuse(*args, **kwargs):
        raise AssertionError("list_views composed the edge index")

    monkeypatch.setattr("sldb.stores.edge_reading.compose_edge_index", refuse)
    monkeypatch.setattr("sldb.store.edge_index.compose.compose_edge_index", refuse)
    assert [(v["name"], v["title"]) for v in api.list_views(a.store)] == [("board", "Board"), ("mine", "Mine")]


def test_a_linked_row_brings_a_declared_list_of_nested_models(stores) -> None:
    """A view over linked stores: the linked row's nested field is read from its own store's
    document (loaded by model and name for that row alone), not left absent."""
    a, b = stores
    phases = [{"name": "design", "state": "done"}]
    a.doc("Board", "a1", {"title": "from A", "phases": []})
    b.doc("Board", "b1", {"title": "from B", "phases": phases})
    section = {"key": "boards", "select": {"model": "Board", "include_linked": True}, "fields": ["title", "phases"]}
    a.doc("ViewDoc", "boards", {"id": "boards", "name": "boards", "title": "Boards", "sections": [section]})
    rows = {row["export_id"]: row for row in api.run_view(a.store, "boards")["sections"]["boards"]["rows"]}
    assert rows["Board:a1"]["fields"] == {"title": "from A", "phases": []}
    assert rows["B:Board:b1"]["fields"] == {"title": "from B", "phases": phases}


def test_load_runtime_documents_with_linked_stores_names_a_model_whose_resolver_returns_none(stores, tmp_path: Path) -> None:
    """`load_runtime_documents(include_linked=True)` with a resolver that declines by returning
    None (`model_type_of`, no exception appended): the unresolved model is named with that
    reason instead of crashing on `errors[-1]` of an empty list."""
    from sldb.stores.edge_reading import model_type_of
    from sldb.store.query import load_runtime_documents
    from sldb.store.runtime_cache import invalidate_runtime_cache

    a, _b = stores
    gone_module = "sldb_t85_linked_gone_models"
    (tmp_path / f"{gone_module}.py").write_text(
        'from pydantic import Field\nfrom sldb.models.structured_doc import StructuredNLDoc\n\n\n'
        'class GoneDoc(StructuredNLDoc):\n    __template__ = "# ⸢rev•title⸥"\n    title: str = Field(description="Title.")\n',
        encoding="utf-8")
    gone_root = tmp_path / "gone"
    gone_root.mkdir()
    gone_store = api.init_store(gone_root).store_path
    api.add_model(gone_store, f"{gone_module}:GoneDoc", str(tmp_path))
    api.create_document(gone_store, "GoneDoc", gone_root / "gonedoc" / "g1.md", {"title": "gone"}, "g1", str(tmp_path))
    api.link_store(a.store, gone_store, name="GONE")
    (tmp_path / f"{gone_module}.py").unlink()
    sys.modules.pop(gone_module, None)
    invalidate_runtime_cache()
    try:
        unresolved: list = []
        docs = load_runtime_documents(a.store, model_type_of, None, include_linked=True, accepted_only=True, unresolved=unresolved)
        named = [entry for entry in unresolved if entry[0] == "GoneDoc"]
        assert [(entry[2], entry[3]) for entry in named] == [("GONE", str(gone_store))]
        error = named[0][4]
        assert "returned None without raising" in str(error) and gone_module in str(error)
        assert [d.name for d in docs if d.store_name == "local"]  # the rest of the federation still loads
    finally:
        sys.modules.pop(gone_module, None)
        invalidate_runtime_cache()


def _linked_store_with_doc(tmp_path: Path, root_name: str, module: str, model: str, py: str) -> Path:
    root = tmp_path / root_name
    root.mkdir()
    store = api.init_store(root).store_path
    api.add_model(store, f"{module}:{model}", py)
    api.create_document(store, model, root / model.lower() / "b1.md", {"title": "from B"}, "b1", py)
    return store


def test_runtime_document_names_the_model_that_could_not_be_imported_instead_of_unknown(tmp_path: Path) -> None:
    """`docs show` (via `runtime_document`) sobre un store enlazado cuyo modelo importa un módulo
    inexistente: el error dice qué modelo no se pudo importar y la excepción original, no
    el genérico Unknown document target."""
    from sldb.store.runtime_cache import invalidate_runtime_cache

    module = "sldb_t95_broken_models"
    (tmp_path / f"{module}.py").write_text(
        'from pydantic import Field\nfrom sldb.models.structured_doc import StructuredNLDoc\n\n\n'
        'class BrokenDoc(StructuredNLDoc):\n    __template__ = "# ⸢rev•title⸥"\n    title: str = Field(description="Title.")\n',
        encoding="utf-8")
    b_store = _linked_store_with_doc(tmp_path, "B", module, "BrokenDoc", str(tmp_path))
    a_root = tmp_path / "A"
    a_root.mkdir()
    a_store = api.init_store(a_root).store_path
    api.link_store(a_store, b_store, name="B")
    # El modelo pasa a importar un módulo que no existe (el caso de un store enlazado
    # cuyo entorno no trae la dependencia del modelo, raíz enlazada incluida).
    (tmp_path / f"{module}.py").write_text(
        'import modulo_que_no_existe_t95  # noqa: F401\n'
        'from pydantic import Field\nfrom sldb.models.structured_doc import StructuredNLDoc\n\n\n'
        'class BrokenDoc(StructuredNLDoc):\n    __template__ = "# ⸢rev•title⸥"\n    title: str = Field(description="Title.")\n',
        encoding="utf-8")
    sys.modules.pop(module, None)
    invalidate_runtime_cache()
    try:
        with pytest.raises(SLDBDocumentTargetError) as caught:
            api.runtime_document(a_store, str(tmp_path), "B:BrokenDoc/b1")
    finally:
        sys.modules.pop(module, None)
        invalidate_runtime_cache()
    message = str(caught.value)
    assert message.startswith("could not import model BrokenDoc of store B: ")
    assert "modulo_que_no_existe_t95" in message
    assert "Unknown document target" not in message


def test_runtime_document_names_a_sys_modules_clash_instead_of_unknown(tmp_path: Path) -> None:
    """Choque en `sys.modules`: dos stores con un módulo del mismo nombre; el primero importado
    gana y el modelo del enlazado no se encuentra en él. El error dice de qué archivo ya
    estaba importado el módulo, no Unknown document target."""
    import importlib

    from sldb.store.runtime_cache import invalidate_runtime_cache

    module = "sldb_t95_clash_models"
    template = (
        'from pydantic import Field\nfrom sldb.models.structured_doc import StructuredNLDoc\n\n\n'
        'class {cls}(StructuredNLDoc):\n    __template__ = "# ⸢rev•title⸥"\n    title: str = Field(description="Title.")\n'
    )
    b_root = tmp_path / "B"
    b_root.mkdir()
    (b_root / f"{module}.py").write_text(template.format(cls="ClashDocB"), encoding="utf-8")
    b_store = api.init_store(b_root).store_path
    api.add_model(b_store, f"{module}:ClashDocB", str(b_root))
    api.create_document(b_store, "ClashDocB", b_root / "clashdocb" / "b1.md", {"title": "from B"}, "b1", str(b_root))
    a_root = tmp_path / "A"
    a_root.mkdir()
    a_file = a_root / f"{module}.py"
    a_file.write_text(template.format(cls="ClashDocA"), encoding="utf-8")
    a_store = api.init_store(a_root).store_path
    api.link_store(a_store, b_store, name="B")
    sys.modules.pop(module, None)
    sys.path.insert(0, str(a_root))
    invalidate_runtime_cache()
    try:
        loaded = importlib.import_module(module)  # el módulo de A queda en sys.modules
        assert Path(loaded.__file__).resolve() == a_file.resolve()
        with pytest.raises(SLDBDocumentTargetError) as caught:
            api.runtime_document(a_store, str(b_root), "B:ClashDocB/b1")
    finally:
        if str(a_root) in sys.path:
            sys.path.remove(str(a_root))
        sys.modules.pop(module, None)
        invalidate_runtime_cache()
    message = str(caught.value)
    assert message.startswith("could not import model ClashDocB of store B: ")
    assert f"module {module} already imported from {a_file.resolve()}" in message
    assert "Unknown document target" not in message
