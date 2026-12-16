"""A graph node's id is its canonical address (AD04).

A synthetic store with a model, a submodel, sections, tags and a linked store: no node id of
its edge index is an old `sldb://` one, each id parses as an address of the grammar (or is
one of the reference spellings: `file:`, `anchor:`, `unresolved:`), and an old id given as
input still finds its node.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

import sldb.api as api
from sldb.store.io import invalidate_index_cache
from sldb.store.runtime_cache import invalidate_runtime_cache

MODULE = "sldb_node_ids_models"
MODELS = '''from pydantic import Field
from sldb.models.structured_doc import StructuredNLDoc


class Book(StructuredNLDoc):
    __semantics__ = {"type": ["knowledge", "book"]}
    __template__ = """# ⸢rev•title⸥

## Overview

Text.
"""
    title: str = Field(description="Book title.")


class Novel(Book):
    __semantics__ = {"type": ["knowledge", "book", "novel"]}
'''
REFERENCE_SPELLINGS = ("file:", "anchor:", "unresolved:")


@pytest.fixture
def store(tmp_path: Path):
    sys.modules.pop(MODULE, None)
    (tmp_path / f"{MODULE}.py").write_text(MODELS, encoding="utf-8")
    py = str(tmp_path)
    stores = {name: _store(tmp_path / name, py) for name in ("a", "b")}
    api.create_document(stores["a"], "Book", tmp_path / "a" / "my-book.md", {"title": "Mine"}, "my-book", py)
    api.create_document(stores["a"], "Novel", tmp_path / "a" / "a-novel.md", {"title": "Told"}, "a-novel", py)
    api.create_document(stores["b"], "Book", tmp_path / "b" / "theirs.md", {"title": "Theirs"}, "theirs", py)
    api.link_store(stores["a"], stores["b"], "b")
    yield stores["a"]
    sys.modules.pop(MODULE, None)
    invalidate_index_cache()
    invalidate_runtime_cache()


def _store(root: Path, py: str) -> Path:
    root.mkdir()
    path = api.init_store(root).store_path
    for model in ("Book", "Novel"):
        api.add_model(path, f"{MODULE}:{model}", py)
    return path


def test_no_node_id_is_an_old_sldb_id(store):
    ids = list(api.load_edge_index(store).nodes)
    assert ids and not [i for i in ids if i.startswith("sldb://")]


def test_every_node_id_is_an_address_or_a_reference_spelling(store):
    for node_id in api.load_edge_index(store).nodes:
        if not node_id.startswith(REFERENCE_SPELLINGS):
            assert api.format_address(api.parse_address(node_id)) == node_id


def test_documents_sections_models_fields_tags_and_the_linked_store(store):
    ids = set(api.load_edge_index(store).nodes)
    expected = {"st/Book", "st/Book/@title", "st/Book/my-book", "st/Novel/a-novel", "b:st/Book/theirs", "se/type.knowledge.book"}
    assert expected <= ids
    assert any(i.startswith("st/Book/my-book#") for i in ids)


def test_an_old_id_given_as_input_still_finds_its_node(store):
    index = api.load_edge_index(store)
    for old, new in (("sldb://document/Book:my-book", "st/Book/my-book"), ("sldb://model/Book", "st/Book"), ("sldb://document/b:Book:theirs", "b:st/Book/theirs")):
        assert api.as_node_id(old) == new and index.node(api.as_node_id(old)) is not None


def test_a_shard_built_under_the_old_version_is_read_with_canonical_ids(store):
    """A linked store nobody rebuilt after AD04 still has shards with `sldb://` ids: read
    through the composing store, they come out as addresses, never mixed with them."""
    from sldb.store.io.shards import load_edges_shard, save_edges_shard
    from sldb.store.layout import edges_store_shard_path
    from sldb.store.models import EdgeContribution, EdgeNodeRecord, EdgeRecord

    linked = store.parent.parent / "b" / ".sldb"
    path = edges_store_shard_path(linked)
    shard = load_edges_shard(path, EdgeContribution)
    old = EdgeContribution(edges_version="8|sections:1", nodes=[*shard.nodes, EdgeNodeRecord(id="sldb://semantic_tag/old.tag", node_type="semantic_tag")],
                           edges=[*shard.edges, EdgeRecord(source="sldb://model/Book", target="sldb://semantic_tag/old.tag", relation="tagged_as")])
    save_edges_shard(path, old)
    invalidate_index_cache()
    ids = set(api.load_edge_index(store).nodes)
    assert "b:se/old.tag" in ids or "se/old.tag" in ids
    assert not [i for i in ids if i.startswith("sldb://")]
