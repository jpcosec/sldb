"""An authored edge can end inside a document: at a value or at a section (AD06).

A RelationDoc's `source_id` / `target_id` take any structural address. The edge ends at the
document's node and keeps the path inside it (`source_path` / `target_path`); the type check
reads the document's model; a path the document does not have is a problem of the edge.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

import sldb.api as api
from sldb.store.io import invalidate_index_cache
from sldb.store.runtime_cache import invalidate_runtime_cache

MODULE = "sldb_edges_any_address_models"
MODELS = '''from pydantic import Field
from sldb.models.structured_doc import StructuredNLDoc


class Spec(StructuredNLDoc):
    __template__ = "# ⸢rev•title⸥\\n\\nOwner: ⸢rev•owner⸥\\n\\n## Scope\\n\\nText."
    title: str = Field(description="Title.")
    owner: str = Field(description="Who owns it.")
'''


class World:
    def __init__(self, base: Path) -> None:
        self.root, self.py = base / "world", str(base)
        self.root.mkdir()
        self.store = api.init_store(self.root).store_path
        api.add_model(self.store, f"{MODULE}:Spec", self.py)
        api.init_relations(self.store, self.py)
        for name, owner in (("a", "ana"), ("b", "bea")):
            self.create("Spec", name, {"title": name.upper(), "owner": owner})
        self.create("RelationTypeDoc", "rt-same-owner", {"title": "same_owner", "name": "same_owner", "direction": "directed", "cardinality": "many_to_many", "axis": "WHERE", "source_types": ["Spec"], "target_types": ["Spec"], "condition": "", "description": "Same owner."})

    def create(self, model: str, name: str, payload: dict) -> None:
        api.create_document(self.store, model, self.root / f"{name}.md", payload, name, self.py)

    def relation(self, name: str, source: str, target: str) -> None:
        self.create("RelationDoc", name, {"title": name, "source_id": source, "target_id": target, "relation_type": "same_owner", "condition": "", "notes": ""})


@pytest.fixture
def world(tmp_path: Path):
    sys.modules.pop(MODULE, None)
    (tmp_path / f"{MODULE}.py").write_text(MODELS, encoding="utf-8")
    yield World(tmp_path)
    sys.modules.pop(MODULE, None)
    invalidate_index_cache()
    invalidate_runtime_cache()


def test_an_edge_from_a_value_to_a_value_keeps_both_paths_and_is_walked(world):
    world.relation("owners", "st/Spec/a/owner", "st/Spec/b/owner")
    [edge] = api.edges_from(world.store, "Spec:a", "same_owner")
    assert (edge.source, edge.target) == ("st/Spec/a", "st/Spec/b")
    assert (edge.metadata["source_path"], edge.metadata["target_path"]) == ("owner", "owner")
    assert api.edges_to(world.store, "Spec:b", "same_owner") == [edge]
    assert api.check_edges(world.store).ok


def test_an_edge_can_end_at_a_section(world):
    world.relation("to-scope", "Spec:a", "st/Spec/b#scope")
    [edge] = api.edges_from(world.store, "Spec:a", "same_owner")
    assert edge.target == "st/Spec/b" and edge.metadata["target_path"] == "#scope" and "source_path" not in edge.metadata
    assert api.check_edges(world.store).ok


def test_a_path_the_document_does_not_have_is_a_problem_of_the_edge(world):
    world.relation("bad", "st/Spec/a/nope", "st/Spec/b#missing")
    errors = api.check_edges(world.store).errors
    assert any("source path 'nope' does not exist in the document" in e for e in errors)
    assert any("target path '#missing' does not exist in the document" in e for e in errors)


def test_document_to_document_edges_do_not_change(world):
    world.relation("plain", "Spec:a", "Spec:b")
    [edge] = api.edges_from(world.store, "Spec:a", "same_owner")
    assert (edge.source, edge.target) == ("st/Spec/a", "st/Spec/b")
    assert "source_path" not in edge.metadata and "target_path" not in edge.metadata
    assert api.check_edges(world.store).ok


def test_edges_show_prints_both_paths(world, capsys):
    from sldb.cli import main as cli_main

    world.relation("owners", "st/Spec/a/owner", "st/Spec/b/owner")
    capsys.readouterr()
    assert cli_main(["edges", "show", "Spec:a", "--relation", "same_owner", "--store", str(world.store)]) == 0
    printed = capsys.readouterr().out
    assert "source_path" in printed and "target_path" in printed and "owner" in printed
