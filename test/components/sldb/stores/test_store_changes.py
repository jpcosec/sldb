"""`store_changes` keeps incoming edges to a stale document even through a submodel.

A shard records a bare declared reference as written, with the models the field allows.
When the stale document is tracked under a submodel of an allowed model (an instance of
a submodel is an instance of its bases), naming the base must still recover the edge.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

import sldb.api as api

MODULE = "sldb_store_changes_test_models"
MODELS = '''from pydantic import Field
from sldb.models.structured_doc import StructuredNLDoc


class Note(StructuredNLDoc):
    __template__ = "# ⸢rev•title⸥"
    title: str = Field(description="Title.")


class Memo(Note):
    pass


class Linked(StructuredNLDoc):
    __references__ = ["about"]
    __reference_models__ = {"about": ["Note"]}
    __template__ = "---\\nabout: ⸢rev•about⸥\\n---\\n\\n# ⸢rev•title⸥"
    title: str = Field(description="Title.")
    about: str = Field(default="", description="Referenced note id.")
'''


class World:
    def __init__(self, base: Path) -> None:
        self.root, self.py = base / "world", str(base)
        self.root.mkdir()
        self.store = api.init_store(self.root).store_path
        for model in ("Note", "Memo", "Linked"):
            api.add_model(self.store, f"{MODULE}:{model}", self.py)
        api.init_relations(self.store, self.py)

    def create(self, model: str, name: str, payload: dict) -> None:
        api.create_document(self.store, model, self.root / f"{model}-{name}.md", payload, name, self.py)


@pytest.fixture
def world(tmp_path: Path):
    (tmp_path / f"{MODULE}.py").write_text(MODELS, encoding="utf-8")
    sys.path.insert(0, str(tmp_path))
    try:
        yield World(tmp_path)
    finally:
        sys.path.remove(str(tmp_path))
        sys.modules.pop(MODULE, None)


def test_store_changes_keeps_an_incoming_edge_whose_target_is_a_submodel_of_the_allowed_model(world: World) -> None:
    world.create("Memo", "m1", {"title": "m1"})
    world.create("Linked", "l1", {"title": "l1", "about": "m1"})
    api.rebuild_edges(world.store, world.py)
    assert [e.target for e in api.edges_from(world.store, "Linked:l1", "references")] == ["sldb://document/Memo:m1"]

    api.mark_document_stale(world.store, "Memo", "m1")
    changes = api.store_changes(world.store, pythonpath=world.py)
    assert "Memo:m1" in changes["stale"]
    incoming = changes["incoming_edges"]["Memo:m1"]
    assert [(e["source"], e["target"], e["relation"]) for e in incoming] == [
        ("sldb://document/Linked:l1", "sldb://document/Memo:m1", "references")
    ]
