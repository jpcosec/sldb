"""A model is named by the store that defines it (AD05).

Two classes with the same name in two stores are two nodes, each with its own fields; a model a
store inherits from a linked store is addressed by the owner (`<owner>:st/Model`), and the
store's documents of that model hang from it.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

import sldb.api as api
from sldb.store.io import invalidate_index_cache
from sldb.store.runtime_cache import invalidate_runtime_cache

LOCAL, ANNEX = "sldb_ad05_local_models", "sldb_ad05_annex_models"
HEAD = "from pydantic import Field\nfrom sldb.models.structured_doc import StructuredNLDoc\n\n\n"
LOCAL_MODELS = HEAD + '''class Book(StructuredNLDoc):
    __template__ = "# ⸢rev•title⸥"
    title: str = Field(description="Title.")
'''
ANNEX_MODELS = HEAD + '''class Book(StructuredNLDoc):
    __template__ = "# ⸢rev•isbn⸥"
    isbn: str = Field(description="ISBN.")


class Note(StructuredNLDoc):
    __template__ = "# ⸢rev•text⸥"
    text: str = Field(description="Text.")
'''


def _store(base: Path, name: str) -> Path:
    root = base / name
    root.mkdir()
    return api.init_store(root).store_path


@pytest.fixture
def stores(tmp_path: Path):
    for module, text in ((LOCAL, LOCAL_MODELS), (ANNEX, ANNEX_MODELS)):
        sys.modules.pop(module, None)
        (tmp_path / f"{module}.py").write_text(text, encoding="utf-8")
    py = str(tmp_path)
    local, annex = _store(tmp_path, "local"), _store(tmp_path, "annex")
    api.add_model(local, f"{LOCAL}:Book", py)
    api.add_model(annex, f"{ANNEX}:Book", py)
    api.add_model(annex, f"{ANNEX}:Note", py)
    for store in (local, annex):
        api.init_relations(store, py)
    api.link_store(local, annex, "annex")
    yield local, annex, py
    for module in (LOCAL, ANNEX):
        sys.modules.pop(module, None)
    invalidate_index_cache()
    invalidate_runtime_cache()


def test_two_models_with_one_name_are_two_nodes_and_their_fields_do_not_mix(stores):
    local, _, _ = stores
    index = api.load_edge_index(local, include_linked=True)
    assert index.node("st/Book") is not None and index.node("annex:st/Book") is not None
    assert index.node("st/Book/@title") is not None and index.node("annex:st/Book/@isbn") is not None
    assert index.node("st/Book/@isbn") is None and index.node("annex:st/Book/@title") is None
    assert {"annex:st/Book", "annex:st/Note"} <= {e.target for e in index.edges_from("annex:st", "has_model")}


def test_an_inherited_model_is_addressed_by_its_owner(stores):
    local, _, py = stores
    api.inherit_model(local, "annex:Note", py)
    api.create_document(local, "Note", local.parent / "n1.md", {"text": "hello"}, "n1", py)
    index = api.load_edge_index(local, include_linked=True)
    [has_model] = [e for e in index.edges_from("st", "has_model") if e.target.endswith("/Note")]
    assert has_model.target == "annex:st/Note" and has_model.metadata.get("origin_store") == "annex"
    assert index.node("st/Note") is None
    assert [e.source for e in index.edges_to("st/Note/n1", "has_document")] == ["annex:st/Note"]
    assert api.check_edges(local).ok


def test_the_owner_name_holds_without_reading_the_linked_store(stores):
    local, _, py = stores
    api.inherit_model(local, "annex:Note", py)
    index = api.load_edge_index(local, include_linked=False)
    assert index.node("st/Note") is None
    assert any(e.target == "annex:st/Note" for e in index.edges_from("st", "has_model"))
