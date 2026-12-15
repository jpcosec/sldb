"""A real `apply_batch` (no MCP in between) refuses a batch whose edges violate their
relation type: types, cardinality or condition, as structured data, writing nothing.
A validation error is an error, never permission to write."""

from __future__ import annotations

import hashlib
import sys
from dataclasses import replace
from pathlib import Path

import pytest

import sldb.api as api
from sldb.stores.documents.batch_edges import EdgeRejection
from sldb.store.io import index_documents

MODULE = "edge_rejection_models_t114"
MODELS = '''from pydantic import Field
from sldb.models.structured_doc import StructuredNLDoc


class Stage(StructuredNLDoc):
    __template__ = "# ⸢rev•title⸥"
    title: str = Field(description="Title.")


class Item(StructuredNLDoc):
    __references__ = ["depends_on"]
    __template__ = "---\\nstatus: ⸢rev•status⸥\\nowner: ⸢optrev•owner⸥\\nstage: ⸢rev•stage⸥\\ndepends_on: ⸢rev,list•depends_on⸥\\n---\\n\\n# ⸢rev•title⸥"
    title: str = Field(description="Title.")
    status: str = Field(description="Column.")
    owner: str = Field(default="", description="Who works on it.")
    stage: str = Field(description="The lifecycle node.")
    depends_on: list = Field(default_factory=list, description="Items this one waits for.")
'''


class World:
    def __init__(self, base: Path) -> None:
        self.root, self.py = base / "world", str(base)
        self.root.mkdir()
        (base / f"{MODULE}.py").write_text(MODELS, encoding="utf-8")
        sys.path.insert(0, str(base))
        self.store = api.init_store(self.root).store_path
        for ref in (f"{MODULE}:Stage", f"{MODULE}:Item"):
            api.add_model(self.store, ref, self.py)
        api.init_relations(self.store, self.py)
        for stage in ("open", "review", "done"):
            self.doc("Stage", stage, {"title": stage})
        self.doc("Item", "i1", {"title": "i1", "status": "open", "owner": "ana", "stage": "Stage:open", "depends_on": []})
        type_change = self.type_doc("moves_to", "many_to_many")
        self.doc("RelationTypeDoc", type_change["id"], type_change["payload"])
        self.doc("RelationDoc", "e-review", edge_payload("e-review", "Stage:open", "Stage:review", "moves_to"))

    def doc(self, model: str, name: str, payload: dict) -> None:
        api.create_document(self.store, model, self.root / model.lower() / f"{name}.md", payload, name, self.py)

    def type_doc(self, name: str, cardinality: str, **fields) -> dict:
        payload = {"title": name, "name": name, "direction": "directed", "cardinality": cardinality, "axis": "", "source_types": ["Stage"], "target_types": ["Stage"], "condition": "", "description": f"{name} type.", **fields}
        return {"id": f"type-{name}", "action": "create", "model": "RelationTypeDoc", "path": f"relationtypedoc/type-{name}.md", "payload": payload}


@pytest.fixture
def world(tmp_path: Path):
    sys.modules.pop(MODULE, None)
    w = World(tmp_path)
    try:
        yield w
    finally:
        sys.path[:] = [p for p in sys.path if p != str(tmp_path)]
        sys.modules.pop(MODULE, None)


def edge_payload(name: str, source: str, target: str, relation_type: str, **extra) -> dict:
    return {"title": name, "source_id": source, "target_id": target, "relation_type": relation_type, "condition": "", "attributes": {}, "notes": "n", **extra}


def edge_change(name: str, source: str = "Stage:open", target: str = "Stage:done", relation_type: str = "moves_to", **extra) -> dict:
    return {"id": name, "action": "create", "model": "RelationDoc", "path": f"relationdoc/{name}.md", "payload": edge_payload(name, source, target, relation_type, **extra)}


def _bookkeeping(path: Path) -> bool:
    return path.name.startswith("index.sqlite") or path.name == "documents_dirty.json"


def snapshot(world: World) -> dict[str, object]:
    files: dict[str, object] = {}
    for base in {world.root, Path(world.store)}:
        for path in sorted(p for p in base.rglob("*") if p.is_file() and ".git" not in p.parts and not _bookkeeping(p)):
            files[str(path)] = hashlib.sha256(path.read_bytes()).hexdigest()
    files["index"] = index_documents.contents(Path(world.store))
    return files


def refused(world: World, changes: list[dict], code: str, count: int = 1) -> EdgeRejection:
    before = snapshot(world)
    with pytest.raises(EdgeRejection) as raised:
        api.apply_batch(world.store, changes, world.py)
    assert [r["code"] for r in raised.value.rejections].count(code) == count, raised.value.rejections
    for rejection in raised.value.rejections:
        assert set(rejection["relation"]) == {"source", "type", "target"} and rejection["message"]
    assert snapshot(world) == before
    return raised.value


def test_a_types_violation_is_rejected_by_a_direct_apply_batch(world: World) -> None:
    rejection = refused(world, [edge_change("edge-wrong", source="Item:i1")], "types")
    assert rejection.rejections[0]["relation"] == {"source": "Item:i1", "type": "moves_to", "target": "Stage:done"}
    assert rejection.rejections[0]["relation_doc"] == "edge-wrong"
    assert not (world.root / "relationdoc/edge-wrong.md").exists()


def test_a_cardinality_violation_is_rejected_by_a_direct_apply_batch(world: World) -> None:
    api.apply_batch(world.store, [world.type_doc("only_one", "one_to_one")], world.py)
    changes = [edge_change("card-1", relation_type="only_one"), edge_change("card-2", relation_type="only_one", target="Stage:review")]
    refused(world, changes, "cardinality", count=2)
    assert not (world.root / "relationdoc/card-1.md").exists()


def test_a_condition_violation_is_rejected_by_a_direct_apply_batch(world: World) -> None:
    refused(world, [edge_change("edge-bad", condition="status = ")], "condition")


def test_a_valid_relation_is_written_by_a_direct_apply_batch(world: World) -> None:
    report = api.apply_batch(world.store, [edge_change("edge-fine")], world.py)
    assert report.applied and report.saved == ["edge-fine"]
    assert (world.root / "relationdoc/edge-fine.md").exists()


def test_changing_an_edges_check_message_text_does_not_change_the_code(world: World, monkeypatch: pytest.MonkeyPatch) -> None:
    import sldb.stores.documents.batch_edges as batch_edges

    real = batch_edges.validate_edge_index_structured

    def retitled(index):
        own, linked = real(index)
        return [replace(v, message="Stage:open has 3 'moves_to' targets but cardinality is one_to_one") for v in own], linked

    monkeypatch.setattr(batch_edges, "validate_edge_index_structured", retitled)
    report = api.plan_batch(world.store, [edge_change("edge-wrong", source="Item:i1")], world.py)
    assert [(r["code"], r["message"]) for r in report.rejections] == [("types", "Stage:open has 3 'moves_to' targets but cardinality is one_to_one")]


def test_an_error_inside_validation_fails_the_write_and_writes_nothing(world: World, monkeypatch: pytest.MonkeyPatch) -> None:
    import sldb.stores.documents.batch_run as apply_batch_module

    def boom(location, changes):
        raise RuntimeError("validation blew up")

    monkeypatch.setattr(apply_batch_module, "batch_edge_violations", boom)
    before = snapshot(world)
    with pytest.raises(RuntimeError, match="validation blew up"):
        api.apply_batch(world.store, [edge_change("edge-fine")], world.py)
    assert snapshot(world) == before
    assert not (world.root / "relationdoc/edge-fine.md").exists()
