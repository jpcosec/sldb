"""One resolver takes any address of the grammar to what it names (AD03).

A synthetic store with a model, a submodel, tagged documents with sections and a linked
store: every form of docs/addressability_model.md resolves, an old spelling resolves through
the normalisation, and a missing thing is a typed error that names the address.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

import sldb.api as api
from sldb.store.io import invalidate_index_cache
from sldb.store.runtime_cache import invalidate_runtime_cache
from sldb.stores.address_values import expand_paths, walk_value

MODULE = "sldb_address_resolve_models"
MODELS = '''from pydantic import Field
from sldb.models.structured_doc import StructuredNLDoc


class Book(StructuredNLDoc):
    __semantics__ = {"type": ["knowledge", "book"]}
    __template__ = """# ⸢rev•title⸥

## Overview

Text.

### Roadmap

More.
"""
    title: str = Field(description="Book title.")


class Novel(Book):
    __semantics__ = {"type": ["knowledge", "book", "novel"]}
'''


@pytest.fixture
def world(tmp_path: Path):
    sys.modules.pop(MODULE, None)
    (tmp_path / f"{MODULE}.py").write_text(MODELS, encoding="utf-8")
    py = str(tmp_path)
    stores = {name: _store(tmp_path / name, py) for name in ("a", "b")}
    api.create_document(stores["a"], "Book", tmp_path / "a" / "my-book.md", {"title": "Mine"}, "my-book", py)
    api.create_document(stores["a"], "Book", tmp_path / "a" / "chapter-1.md", {"title": "One"}, "chapter-1", py)
    api.create_document(stores["a"], "Novel", tmp_path / "a" / "a-novel.md", {"title": "Told"}, "a-novel", py)
    api.create_document(stores["b"], "Book", tmp_path / "b" / "theirs.md", {"title": "Theirs"}, "theirs", py)
    api.link_store(stores["a"], stores["b"], "b")
    yield stores["a"]
    sys.modules.pop(MODULE, None)
    invalidate_index_cache()
    invalidate_runtime_cache()


def _store(root: Path, py: str) -> Path:
    root.mkdir()
    store = api.init_store(root).store_path
    for model in ("Book", "Novel"):
        api.add_model(store, f"{MODULE}:{model}", py)
    return store


def test_the_store_a_model_and_a_field_of_the_model(world):
    assert api.resolve_address(world, "st")["store_path"] == str(world)
    assert api.resolve_address(world, "st/Novel")["bases"][0] == "Book"
    field = api.resolve_address(world, "st/Book/@title")
    assert (field["kind"], field["field"]["name"], field["field"]["required"]) == ("model_field", "title", True)


def test_a_document_a_value_and_a_section(world):
    doc = api.resolve_address(world, "st/Book/my-book")
    assert (doc["kind"], doc["path"]) == ("document", "my-book.md")
    assert api.resolve_address(world, "st/Book/my-book/title")["value"] == "Mine"
    sections = {s["heading_path"] for s in _sections(world)}
    roadmap = next(p for p in sections if p.endswith("roadmap"))
    found = api.resolve_address(world, f"st/Book/my-book#{roadmap}")
    assert (found["kind"], found["title"]) == ("section", "Roadmap")
    assert found["line_start"] < found["line_end"]


def _sections(world):
    from sldb.stores.address_values import section_rows
    return section_rows(world, {"path": "my-book.md"})


def test_a_meaning_reaches_the_tags_below_it(world):
    assert api.resolve_address(world, "se/type.knowledge.book.novel") == ["st/Novel/a-novel"]
    every = api.resolve_address(world, "se/type.knowledge")
    assert every == ["st/Book/chapter-1", "st/Book/my-book", "st/Novel/a-novel"]
    assert "type" in api.resolve_address(world, "se")


def test_a_semantic_wildcard(world):
    assert api.resolve_address(world, "se/type.knowledge.*") == ["st/Book/chapter-1", "st/Book/my-book", "st/Novel/a-novel"]
    assert api.resolve_address(world, "se/type.knowledge.book.**") == ["st/Novel/a-novel"]


def test_a_family_and_wildcards_resolve_to_lists(world):
    assert api.resolve_address(world, "st/Book+") == ["st/Book", "st/Novel"]
    assert api.resolve_address(world, "st/Book+/a-novel") == ["st/Novel/a-novel"]
    assert api.resolve_address(world, "st/Book/chapter-*") == ["st/Book/chapter-1"]
    assert api.resolve_address(world, "st/Book/*/title") == ["st/Book/chapter-1/title", "st/Book/my-book/title"]


def test_a_linked_store_by_its_prefix(world):
    assert api.resolve_address(world, "b:st/Book/theirs/title")["value"] == "Theirs"
    assert api.resolve_address(world, "b:st/Book/*") == ["b:st/Book/theirs"]


def test_an_old_spelling_is_refused_naming_the_canonical_address_and_an_export_id_resolves(world):
    with pytest.raises(api.AddressError, match="write st/Book/my-book/title"):
        api.resolve_address(world, "st.{Book}.my-book.title")
    with pytest.raises(api.AddressError, match="write st/Book/my-book"):
        api.edges_from(world, "sldb://document/Book:my-book")
    assert api.resolve_address(world, "Book:my-book")["path"] == "my-book.md"


@pytest.mark.parametrize("address", [
    "st/Missing", "st/Book/@nope", "st/Book/nope", "st/Book/my-book/nope",
    "st/Book/my-book#nope", "zz:st/Book",
])
def test_a_missing_thing_is_a_typed_error_naming_the_address(world, address):
    with pytest.raises(api.AddressNotFound) as caught:
        api.resolve_address(world, address)
    assert address in str(caught.value)


def test_a_malformed_address_is_an_address_error(world):
    with pytest.raises(api.AddressError):
        api.resolve_address(world, "st//x")


def test_a_value_path_walks_dicts_and_lists():
    value = {"rows": [{"status": "open"}, {"status": "done"}]}
    assert walk_value(value, ("rows", "1", "status")) == (True, "done")
    assert walk_value(value, ("rows", "2")) == (False, None)
    assert expand_paths(value, ("rows", "*", "status")) == [("rows", "0", "status"), ("rows", "1", "status")]
