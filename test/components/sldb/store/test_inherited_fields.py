"""`__inherits__`: fields a document inherits from the documents it names, derived when the index
is composed as `<field>__effective` (never written to a shard), read by predicates and views.

An Item names its parents in `parents`. `tags` is a union (parents first, then its own),
`goal` the first filled (its own, else a parent's) and `checks` a union only while
`inherit_checks` is true. The kept (layered) composition equals the one read from scratch.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

import sldb.api as api
from sldb.stores.edge_reading import model_type_of
from sldb.ports.command_scope import command_scope
from sldb.core.exceptions import SLDBModelError
from sldb.store import documents_hash
from sldb.store.edge_index.compose import compose_edge_index, compose_from_scratch, invalidate_composed_edge_indexes
from sldb.store.edge_index.federation import federated_stores

MODULE = "sldb_inherited_fields_models"
MODELS = '''from pydantic import Field
from sldb.models.structured_doc import StructuredNLDoc


class Item(StructuredNLDoc):
    __references__ = ["parents"]
    __inherits__ = {"from": "parents", "fields": {"tags": "union", "goal": "first", "checks": {"mode": "union", "when": "inherit_checks"}}}
    __template__ = "---\\nid: ⸢rev•id⸥\\nparents: ⸢rev,list•parents⸥\\ntags: ⸢rev,list•tags⸥\\ngoal: ⸢rev•goal⸥\\nchecks: ⸢rev,list•checks⸥\\ninherit_checks: ⸢rev•inherit_checks⸥\\n---\\n\\n# ⸢rev•title⸥"
    id: str = Field(description="Id.")
    title: str = Field(description="Title.")
    parents: list[str] = Field(default_factory=list, description="Items this one inherits from.")
    tags: list[str] = Field(default_factory=list, description="Tags.")
    goal: str = Field(default="", description="Goal.")
    checks: list[str] = Field(default_factory=list, description="Checks.")
    inherit_checks: bool = Field(default=False, description="Whether the checks are inherited too.")


class Broken(StructuredNLDoc):
    __inherits__ = {"from": "nowhere", "fields": {"title": "union"}}
    __template__ = "# ⸢rev•title⸥"
    title: str = Field(description="Title.")
'''


def item(name: str, **fields) -> dict:
    return {"id": name, "title": name, "parents": [], "tags": [], "goal": "", "checks": [], "inherit_checks": False, **fields}


class World:
    def __init__(self, base: Path) -> None:
        self.root, self.py = base / "world", str(base)
        self.root.mkdir()
        self.store = api.init_store(self.root).store_path
        api.add_model(self.store, f"{MODULE}:Item", self.py)
        self.create("grand", item("grand", tags=["g"], goal="grand goal", checks=["pytest"]))
        self.create("parent", item("parent", parents=["grand"], tags=["p", "g"]))
        self.create("child", item("child", parents=["parent"], tags=["c"], checks=["lint"], inherit_checks=True))
        self.create("plain", item("plain", parents=["parent"], checks=["own"]))

    def create(self, name: str, payload: dict) -> None:
        api.create_document(self.store, "Item", self.root / f"{name}.md", payload, name, self.py)

    def save(self, name: str, payload: dict) -> None:
        api.save_document_payload(self.store, "Item", name, payload, self.py)

    def effective(self, name: str) -> dict:
        with command_scope():
            payload = compose_edge_index(self.store, False, (), model_type_of).nodes[f"sldb://document/Item:{name}"].payload
        return {k: v for k, v in payload.items() if k.endswith("__effective")}


@pytest.fixture
def world(tmp_path: Path):
    (tmp_path / f"{MODULE}.py").write_text(MODELS, encoding="utf-8")
    sys.path.insert(0, str(tmp_path))
    invalidate_composed_edge_indexes()
    try:
        yield World(tmp_path)
    finally:
        sys.path.remove(str(tmp_path))
        sys.modules.pop(MODULE, None)
        invalidate_composed_edge_indexes()


def test_a_document_inherits_down_the_chain_by_mode(world: World) -> None:
    assert world.effective("grand") == {"tags__effective": ["g"], "goal__effective": "grand goal", "checks__effective": ["pytest"]}
    assert world.effective("parent") == {"tags__effective": ["g", "p"], "goal__effective": "grand goal", "checks__effective": []}
    # `inherit_checks` is on: the parent's effective checks (its own, empty: its flag is off) then its own.
    assert world.effective("child") == {"tags__effective": ["g", "p", "c"], "goal__effective": "grand goal", "checks__effective": ["lint"]}
    # The flag off keeps its own checks; the union and the first-filled modes still inherit.
    assert world.effective("plain") == {"tags__effective": ["g", "p"], "goal__effective": "grand goal", "checks__effective": ["own"]}


def test_the_derived_values_are_never_written_to_the_document(world: World) -> None:
    text = (world.root / "child.md").read_text(encoding="utf-8")
    assert "__effective" not in text and "grand goal" not in text


def test_a_change_in_a_parent_reaches_its_descendants_and_the_kept_index_equals_the_one_from_scratch(world: World) -> None:
    world.save("grand", item("grand", tags=["g2"], goal="new goal", checks=["pytest"]))
    assert world.effective("child")["tags__effective"] == ["g2", "p", "g", "c"]
    assert world.effective("child")["goal__effective"] == "new goal"
    with command_scope():
        kept = compose_edge_index(world.store, False, (), model_type_of)
    stores = federated_stores(world.store.resolve(), False)
    documents_hash.new_operation(stores[0][0])
    scratch = compose_from_scratch(stores, frozenset(), model_type_of)
    assert {k: n.payload for k, n in kept.nodes.items()} == {k: n.payload for k, n in scratch.nodes.items()}
    assert kept.payload_fields == scratch.payload_fields and "goal__effective" in kept.payload_fields["Item"]


def test_a_cycle_is_skipped_instead_of_looping(world: World) -> None:
    world.save("grand", item("grand", parents=["child"], tags=["g"], goal="grand goal"))
    assert world.effective("child")["tags__effective"] == ["g", "p", "c"]


def test_predicates_and_views_read_the_effective_value(world: World) -> None:
    rows = api.select_documents(world.store, {"model": "Item", "where": 'goal__effective = "grand goal" and nonempty(checks__effective)'})
    assert sorted(r["name"] for r in rows) == ["child", "grand", "plain"]


def test_a_declaration_naming_a_field_the_model_lacks_is_refused(world: World) -> None:
    with pytest.raises(SLDBModelError, match="__inherits__"):
        api.add_model(world.store, f"{MODULE}:Broken", world.py)
