"""Composed views (GD25): a `ViewDoc` with `params` and `sections` evaluated by `run_view`.

The store: an `Item` (status, owner, depends_on) with a lifecycle of `Stage` documents joined
by `moves_to` edges, a `RuleDoc` on the owner, and a `Receipt` that records a fact sldb does
not compute (a receipt of an external event) pointing at an item. The tablero view groups the
items by status in a declared order and adds neighbours, findings and transitions per row.
"""

from __future__ import annotations

import json
import statistics
import sys
import time
from pathlib import Path

import pytest

import sldb.api as api
from sldb.cli import main as cli_main
from sldb.core.exceptions import SLDBDocumentTargetError, SLDBValidationError

MODULE = "sldb_gd25_view_models"
MODELS = '''from pydantic import BaseModel, Field
from sldb.models.structured_doc import StructuredNLDoc


class Stage(StructuredNLDoc):
    __template__ = "# ⸢rev•title⸥"
    title: str = Field(description="Title.")


class Item(StructuredNLDoc):
    __references__ = ["depends_on"]
    __template__ = "---\\nstatus: ⸢rev•status⸥\\nowner: ⸢optrev•owner⸥\\nstage: ⸢rev•stage⸥\\ndepends_on: ⸢rev,list•depends_on⸥\\n---\\n\\n# ⸢rev•title⸥"
    title: str = Field(description="Title.")
    status: str = Field(description="Column of the tablero.")
    owner: str = Field(default="", description="Who works on it.")
    stage: str = Field(description="The lifecycle node the item is at (`Stage:<name>`).")
    depends_on: list = Field(default_factory=list, description="Items this one waits for.")


class Phase(BaseModel):
    name: str = Field(description="Phase name.")
    state: str = Field(description="Phase state.")


class Board(StructuredNLDoc):
    __template__ = "# ⸢rev•title⸥\\n\\n⸢rev,table[name,state]•phases⸥"
    title: str = Field(description="Title.")
    phases: list[Phase] = Field(default_factory=list, description="Phases, nested models.")


class Tagged(StructuredNLDoc):
    __template__ = "---\\nstatus: ⸢rev•status⸥\\ntags: ⸢rev,list•tags⸥\\nchecks: ⸢rev,list•checks⸥\\n---\\n\\n# ⸢rev•title⸥"
    title: str = Field(description="Title.")
    status: str = Field(description="State.")
    tags: list = Field(default_factory=list, description="namespace:value tags.")
    checks: list = Field(default_factory=list, description="Check names, in any order.")


class Receipt(StructuredNLDoc):
    __references__ = ["item"]
    __template__ = "---\\nitem: ⸢rev•item⸥\\nkind: ⸢rev•kind⸥\\n---\\n\\n# ⸢rev•title⸥"
    title: str = Field(description="Title.")
    item: str = Field(description="The item the external fact is about.")
    kind: str = Field(description="What kind of fact.")
'''
RULE = {"title": "owned", "subject": "model <= Item", "condition": "nonempty(owner)", "severity": "error", "moment": "on_transition", "message": "needs an owner"}
TABLERO = {
    "id": "tablero", "name": "tablero", "title": "Tablero",
    "params": [{"name": "owner", "default": "ana"}],
    "sections": [
        {"key": "cards", "select": {"model": "Item"}, "fields": ["title", "status", "owner"], "group_by": "status", "group_order": ["open", "review", "done"],
         "edges": [{"relation": "depends_on", "direction": "out", "as": "depends_on"}, {"relation": "depends_on", "direction": "in", "as": "blocked_by"}, {"relation": "item", "direction": "in", "as": "receipts"}],
         "rules": ["owned"], "transitions": {"from_field": "stage", "relation": "moves_to"}},
        {"key": "mine", "select": {"model": "Item", "where": "owner = {owner}"}, "fields": ["title"]},
    ],
}
ITEMS = [("i1", "open", "ana", []), ("i2", "open", "", ["i1"]), ("i3", "review", "bo", ["i1", "i2"]), ("i4", "done", "ana", [])]


class World:
    def __init__(self, base: Path) -> None:
        self.root, self.py = base / "world", str(base)
        self.root.mkdir()
        self.store = api.init_store(self.root).store_path
        for ref in (f"{MODULE}:Stage", f"{MODULE}:Item", f"{MODULE}:Receipt", f"{MODULE}:Board", f"{MODULE}:Tagged", "sldb.models.rule_doc:RuleDoc", "sldb.models.notation_models:ViewDoc"):
            api.add_model(self.store, ref, self.py)
        api.init_relations(self.store, self.py)
        self._lifecycle()
        for name, status, owner, depends_on in ITEMS:
            self.item(name, status, owner, depends_on)
        self.doc("RuleDoc", "owned", RULE)
        self.doc("Receipt", "r1", {"title": "merged upstream", "item": "Item:i1", "kind": "evidence"})
        self.doc("ViewDoc", "tablero", TABLERO)

    def _lifecycle(self) -> None:
        for stage in ("open", "review", "done"):
            self.doc("Stage", stage, {"title": stage})
        self.doc("RelationTypeDoc", "rt-moves", {"title": "moves", "name": "moves_to", "source_types": ["Stage"], "target_types": ["Stage"], "description": "A transition."})
        self.doc("RelationDoc", "e-review", {"title": "review", "source_id": "Stage:open", "target_id": "Stage:review", "relation_type": "moves_to", "condition": 'status = "open"', "attributes": {"sets": {"status": "review"}}})
        self.doc("RelationDoc", "e-done", {"title": "done", "source_id": "Stage:review", "target_id": "Stage:done", "relation_type": "moves_to", "attributes": {"sets": {"status": "done"}, "terminal": True}})

    def doc(self, model: str, name: str, payload: dict) -> None:
        api.create_document(self.store, model, self.root / model.lower() / f"{name}.md", payload, name, self.py)

    def item(self, name: str, status: str, owner: str, depends_on: list[str]) -> None:
        self.doc("Item", name, {"title": name.upper(), "status": status, "owner": owner, "stage": f"Stage:{status}", "depends_on": [f"Item:{d}" for d in depends_on]})

    def save(self, model: str, name: str, payload: dict) -> None:
        api.save_document_payload(self.store, model, name, payload, self.py)

    def cli(self, capsys, *argv: str) -> dict:
        cli_main(["--envelope", *argv, "--store", str(self.store), "--pythonpath", self.py])
        return json.loads(capsys.readouterr().out)


@pytest.fixture
def world(tmp_path: Path):
    (tmp_path / f"{MODULE}.py").write_text(MODELS, encoding="utf-8")
    sys.path.insert(0, str(tmp_path))
    try:
        yield World(tmp_path)
    finally:
        sys.path.remove(str(tmp_path))
        sys.modules.pop(MODULE, None)


def _cards(result: dict) -> dict[str, dict]:
    return {row["name"]: row for group in result["sections"]["cards"]["groups"] for row in group["rows"]}


def test_the_tablero_groups_the_columns_in_the_declared_order_and_a_column_without_rows_stays(world: World) -> None:
    result = api.run_view(world.store, "tablero")
    assert result["view"] == "tablero" and result["params"] == {"owner": "ana"}
    groups = result["sections"]["cards"]["groups"]
    assert [(g["value"], [r["name"] for r in g["rows"]]) for g in groups] == [("open", ["i1", "i2"]), ("review", ["i3"]), ("done", ["i4"])]
    world.save("Item", "i4", {"title": "I4", "status": "open", "owner": "ana", "stage": "Stage:open", "depends_on": []})
    groups = api.run_view(world.store, "tablero")["sections"]["cards"]["groups"]
    assert [(g["value"], len(g["rows"])) for g in groups] == [("open", 3), ("review", 1), ("done", 0)]


def test_a_row_has_its_fields_and_the_keys_its_section_declares(world: World) -> None:
    row = _cards(api.run_view(world.store, "tablero"))["i3"]
    assert {k: row[k] for k in ("export_id", "model", "name", "path", "fields")} == {"export_id": "Item:i3", "model": "Item", "name": "i3", "path": "item/i3.md", "fields": {"title": "I3", "status": "review", "owner": "bo"}}
    assert sorted(row) == ["address", "blocked", "blocked_by", "depends_on", "export_id", "fields", "findings", "holding", "model", "name", "path", "receipts", "version", "waiting"]


def test_edges_add_the_incoming_and_outgoing_depends_on_ids(world: World) -> None:
    cards = _cards(api.run_view(world.store, "tablero"))
    assert cards["i3"]["depends_on"] == ["Item:i1", "Item:i2"] and cards["i3"]["blocked_by"] == []
    assert cards["i1"]["depends_on"] == [] and cards["i1"]["blocked_by"] == ["Item:i2", "Item:i3"]


def test_a_declared_project_graph_maps_its_neighbours_reading_the_tracked_paths_once_per_view(world: World, monkeypatch: pytest.MonkeyPatch) -> None:
    from sldb.stores.store_declaration import load_declaration, save_declaration
    from sldb.views import view_reading

    mentions = {"kinds": ["item"], "patterns": [{"regex": r"\bItem:(?P<n>i\d+)\b", "target": "item:{n}"}], "role": "depends_on", "locator": "item"}
    graph = {"document_extractor": "d", "file_extractor": "f", "edge_extractor": "e", "surfaces": [{"kind": "item", "directory": "item", "pattern": "*.md"}], "line_mentions": [mentions]}
    save_declaration(world.store, load_declaration(world.store).model_copy(update={"project_graph": graph}))
    calls, tracked_ids = [], view_reading.tracked_ids
    monkeypatch.setattr(view_reading, "tracked_ids", lambda index: calls.append(index) or tracked_ids(index))

    cards = _cards(api.run_view(world.store, "tablero"))

    assert cards["i3"]["depends_on"] == ["Item:i1", "Item:i2"]
    assert cards["i1"]["blocked_by"] == ["Item:i2", "Item:i3"]
    assert len(calls) == 1


def test_rules_add_the_findings_with_the_clause_that_decided_them(world: World) -> None:
    cards = _cards(api.run_view(world.store, "tablero"))
    assert cards["i1"]["findings"] == []
    [finding] = cards["i2"]["findings"]
    assert (finding["level"], finding["code"], finding["subject"]) == ("error", "rules/owned", "Item:i2")
    assert finding["what"] == 'needs an owner | nonempty(owner) (seen: {"owner":""})'


def test_transitions_give_the_holding_edges_with_effects_and_the_blocked_ones_with_their_finding(world: World) -> None:
    cards = _cards(api.run_view(world.store, "tablero"))
    [edge] = cards["i1"]["holding"]
    assert (edge["source"], edge["target"], edge["effects"], edge["findings"]) == ("st/Stage/open", "st/Stage/review", {"sets": {"status": "review"}, "terminal": False}, [])
    assert cards["i1"]["blocked"] == []
    assert cards["i2"]["holding"] == []
    [blocked] = cards["i2"]["blocked"]
    assert blocked["target"] == "st/Stage/review" and [f["code"] for f in blocked["findings"]] == ["rules/owned"]
    assert cards["i3"]["holding"][0]["effects"] == {"sets": {"status": "done"}, "terminal": True}
    assert cards["i4"]["holding"] == [] and cards["i4"]["blocked"] == []


def test_a_param_filters_and_its_default_applies_when_absent(world: World) -> None:
    names = lambda result: [row["name"] for row in result["sections"]["mine"]["rows"]]
    assert names(api.run_view(world.store, "tablero")) == ["i1", "i4"]
    assert names(api.run_view(world.store, "tablero", {"owner": "bo"})) == ["i3"]
    assert api.run_view(world.store, "tablero", {"owner": "bo"})["params"] == {"owner": "bo"}


def test_a_receipt_of_an_external_fact_reaches_the_item_row_through_edges_without_consumer_code(world: World) -> None:
    cards = _cards(api.run_view(world.store, "tablero"))
    assert cards["i1"]["receipts"] == ["Receipt:r1"] and cards["i2"]["receipts"] == []
    world.doc("Receipt", "r2", {"title": "reviewed", "item": "Item:i2", "kind": "evidence"})
    assert _cards(api.run_view(world.store, "tablero"))["i2"]["receipts"] == ["Receipt:r2"]


def test_the_revision_moves_when_an_item_a_rule_or_a_new_edge_moves_and_not_otherwise(world: World) -> None:
    first = api.run_view(world.store, "tablero")["revision"]
    assert api.run_view(world.store, "tablero")["revision"] == first
    world.save("Item", "i1", {"title": "I1 again", "status": "open", "owner": "ana", "stage": "Stage:open", "depends_on": []})
    second = api.run_view(world.store, "tablero")["revision"]
    assert second != first
    world.save("RuleDoc", "owned", {**RULE, "message": "an owner, please"})
    third = api.run_view(world.store, "tablero")["revision"]
    assert third not in (first, second)
    world.doc("Receipt", "r2", {"title": "reviewed", "item": "Item:i2", "kind": "evidence"})
    assert api.run_view(world.store, "tablero")["revision"] not in (first, second, third)


def test_a_view_doc_whose_selector_does_not_parse_is_refused_on_write(world: World) -> None:
    bad = {**TABLERO, "id": "bad", "name": "bad", "sections": [{"key": "k", "select": {"model": "Item", "where": "owner = = 1"}}]}
    with pytest.raises(Exception, match="where"):
        world.doc("ViewDoc", "bad", bad)
    unknown = {**TABLERO, "id": "bad", "name": "bad", "sections": [{"key": "k", "select": {"colour": "red"}}]}
    with pytest.raises(Exception, match="unknown selector keys"):
        world.doc("ViewDoc", "bad", unknown)
    undeclared = {**TABLERO, "id": "bad", "name": "bad", "sections": [{"key": "k", "select": {"model": "Item", "where": "owner = {who}"}}]}
    with pytest.raises(Exception, match="undeclared params"):
        world.doc("ViewDoc", "bad", undeclared)
    assert not api.doc_exists(world.store, "ViewDoc/bad")


def test_a_view_doc_named_projection_is_refused_on_write(world: World) -> None:
    with pytest.raises(Exception, match="reserved"):
        world.doc("ViewDoc", "projection", {**TABLERO, "id": "projection", "name": "projection"})
    assert not api.doc_exists(world.store, "ViewDoc/projection")


def test_run_view_refuses_a_projection_view_naming_it_and_an_unknown_view(world: World) -> None:
    world.doc("ViewDoc", "graph", {"id": "graph", "name": "graph", "title": "Graph", "nodes": [{"model": "Item"}]})
    with pytest.raises(SLDBValidationError, match="'graph' is a projection view"):
        api.run_view(world.store, "graph")
    with pytest.raises(SLDBDocumentTargetError, match="Unknown view: nope"):
        api.run_view(world.store, "nope")
    assert [v["name"] for v in api.list_views(world.store)] == ["tablero"]


def test_a_rule_the_store_lacks_is_an_error_naming_it_when_the_view_runs(world: World) -> None:
    orphan = {**TABLERO, "id": "orphan", "name": "orphan", "sections": [{"key": "k", "select": {"model": "Item"}, "rules": ["nope"]}]}
    world.doc("ViewDoc", "orphan", orphan)
    with pytest.raises(SLDBDocumentTargetError, match="view 'orphan', section 'k': unknown RuleDoc 'nope'"):
        api.run_view(world.store, "orphan")


def test_params_are_checked_against_the_declaration(world: World) -> None:
    strict = {**TABLERO, "id": "strict", "name": "strict", "params": [{"name": "owner", "required": True}], "sections": [TABLERO["sections"][1]]}
    world.doc("ViewDoc", "strict", strict)
    with pytest.raises(SLDBValidationError, match=r"requires params \['owner'\]"):
        api.run_view(world.store, "strict")
    with pytest.raises(SLDBValidationError, match=r"declares no params \['who'\]"):
        api.run_view(world.store, "strict", {"owner": "ana", "who": "x"})
    with pytest.raises(SLDBValidationError, match="must be strings"):
        api.run_view(world.store, "strict", {"owner": 3})
    with pytest.raises(SLDBValidationError, match="double quote"):
        api.run_view(world.store, "strict", {"owner": 'a"b'})
    assert [r["name"] for r in api.run_view(world.store, "strict", {"owner": "bo"})["sections"]["mine"]["rows"]] == ["i3"]


def test_list_views_describes_the_composed_views_only(world: World) -> None:
    world.doc("ViewDoc", "graph", {"id": "graph", "name": "graph", "title": "Graph", "nodes": [{"model": "Item"}]})
    assert api.list_views(world.store) == [{"name": "tablero", "title": "Tablero", "params": [{"name": "owner", "required": False, "default": "ana"}], "sections": ["cards", "mine"]}]
    assert [v["ref"] for v in api.list_projection_views(world.store, world.py)] == ["ViewDoc:graph", "ViewDoc:tablero"]


def test_the_cli_runs_and_lists_views_with_the_envelope(world: World, capsys) -> None:
    run = world.cli(capsys, "views", "run", "tablero", "--param", "owner=bo", "--format", "json")
    assert run["ok"] is True and run["command"] == "views run"
    assert run["data"] == api.run_view(world.store, "tablero", {"owner": "bo"})
    listed = world.cli(capsys, "views", "list", "--format", "json")
    assert listed["ok"] is True and listed["data"] == {"views": api.list_views(world.store)}
    missing = world.cli(capsys, "views", "run", "nope", "--format", "json")
    assert (missing["ok"], missing["error"]["type"], missing["exit"]) == (False, "docs/missing", 1)
    undeclared = world.cli(capsys, "views", "run", "tablero", "--param", "who=x", "--format", "json")
    assert (undeclared["error"]["type"], undeclared["exit"]) == ("validate/rejected", 3)
    repeated = world.cli(capsys, "views", "run", "tablero", "--param", "owner=a", "--param", "owner=b")
    assert (repeated["error"]["type"], repeated["exit"]) == ("cli/usage", 6)
    malformed = world.cli(capsys, "views", "run", "tablero", "--param", "owner")
    assert malformed["error"]["type"] == "cli/usage"


def test_the_cli_prints_a_text_tablero(world: World, capsys) -> None:
    assert cli_main(["views", "run", "tablero", "--store", str(world.store), "--pythonpath", world.py]) == 0
    out = capsys.readouterr().out
    assert "cards" in out and "open" in out and "Item:i1" in out
    assert cli_main(["views", "list", "--store", str(world.store), "--pythonpath", world.py]) == 0
    assert "tablero" in capsys.readouterr().out


def test_the_tablero_over_two_hundred_items_runs_warm_under_a_second(world: World) -> None:
    for n in range(5, 205):
        world.item(f"i{n}", ("open", "review", "done")[n % 3], ("ana", "bo", "")[n % 3], [f"i{n - 1}"])
    api.run_view(world.store, "tablero")
    timings = []
    for _ in range(5):
        start = time.perf_counter()
        result = api.run_view(world.store, "tablero")
        timings.append(time.perf_counter() - start)
    assert sum(len(g["rows"]) for g in result["sections"]["cards"]["groups"]) == 204
    print(f"\nq12 tablero over 204 items, warm, median of 5: {statistics.median(timings):.3f} s (runs: {[round(t, 3) for t in timings]})")
    assert statistics.median(timings) < 1.0


def test_transitions_qualify_a_bare_node_follow_several_relations_and_list_the_edges_still_waiting(world: World) -> None:
    """A row naming its node bare (`open`) with `from_model: Stage`, two relations, and the edges whose condition does not hold."""
    world.doc("RelationTypeDoc", "rt-skips", {"title": "skips", "name": "skips_to", "source_types": ["Stage"], "target_types": ["Stage"], "description": "A shortcut."})
    world.doc("RelationDoc", "e-skip", {"title": "skip", "source_id": "Stage:open", "target_id": "Stage:done", "relation_type": "skips_to", "condition": 'owner = "nobody"', "attributes": {"sets": {"status": "done"}}})
    world.doc("Item", "bare", {"title": "BARE", "status": "open", "owner": "ana", "stage": "open", "depends_on": []})
    section = {"key": "bare", "select": {"model": "Item", "ref": "bare"}, "fields": ["title"], "transitions": {"from_field": "stage", "from_model": "Stage", "relation": ["moves_to", "skips_to"]}}
    world.doc("ViewDoc", "bare-view", {"id": "bare-view", "name": "bare-view", "title": "Bare", "sections": [section]})
    [row] = api.run_view(world.store, "bare-view")["sections"]["bare"]["rows"]
    assert [e["target"] for e in row["holding"]] == ["st/Stage/review"]
    assert [(e["target"], e["metadata"]["condition"]) for e in row["waiting"]] == [("st/Stage/done", 'owner = "nobody"')]


def test_a_view_row_brings_a_declared_list_of_nested_models(world: World) -> None:
    """A named list of nested models reaches the row serialized, from the index projection
    itself, which keeps dicts and lists of objects."""
    phases = [{"name": "design", "state": "done"}, {"name": "build", "state": "open"}]
    world.doc("Board", "b1", {"title": "B1", "phases": phases})
    world.doc("Board", "b2", {"title": "B2", "phases": []})
    section = {"key": "boards", "select": {"model": "Board"}, "fields": ["title", "phases"]}
    world.doc("ViewDoc", "board-phases", {"id": "board-phases", "name": "board-phases", "title": "Boards", "sections": [section]})
    rows = {row["name"]: row for row in api.run_view(world.store, "board-phases")["sections"]["boards"]["rows"]}
    assert rows["b1"]["fields"] == {"title": "B1", "phases": phases}
    assert rows["b2"]["fields"] == {"title": "B2", "phases": []}
    assert api.edge_node(world.store, "Board:b1").payload == {"phases": phases, "title": "B1"}
    world.save("Board", "b1", {"title": "B1", "phases": [{"name": "design", "state": "open"}]})
    rows = {row["name"]: row for row in api.run_view(world.store, "board-phases")["sections"]["boards"]["rows"]}
    assert rows["b1"]["fields"]["phases"] == [{"name": "design", "state": "open"}]


def test_a_view_with_a_nested_field_reads_it_from_the_index(world: World, monkeypatch: pytest.MonkeyPatch) -> None:
    """The projection now carries the nested field, so no document is loaded for it."""
    from sldb.views import view_reading

    phases = [{"name": "design", "state": "done"}]
    world.doc("Board", "b1", {"title": "B1", "phases": phases})
    world.doc("Board", "b2", {"title": "B2", "phases": []})
    section = {"key": "boards", "select": {"model": "Board", "ref": "b1"}, "fields": ["title", "phases"]}
    world.doc("ViewDoc", "one-board", {"id": "one-board", "name": "one-board", "title": "One", "sections": [section]})
    wanted_seen: list = []
    original = view_reading.load_runtime_documents_for

    def spy(store_path, resolver, wanted, include_linked=False):
        wanted_seen.extend(wanted)
        return original(store_path, resolver, wanted, include_linked=include_linked)

    monkeypatch.setattr(view_reading, "load_runtime_documents_for", spy)
    [row] = api.run_view(world.store, "one-board")["sections"]["boards"]["rows"]
    assert row["fields"] == {"title": "B1", "phases": phases}
    assert wanted_seen == []


def _rows(result: dict) -> list[dict]:
    """Every row of a run_view result, grouped sections included."""
    found = []
    for section in result["sections"].values():
        found += section.get("rows", [])
        for group in section.get("groups", []):
            found += group.get("rows", [])
    return found


def test_each_row_carries_its_document_version_and_editing_the_view_does_not_move_it(world: World) -> None:
    """A UI edits a row with the row's `version` (the `expected_version` of `apply_batch`);
    the view's `revision` keys the whole result and moves when the ViewDoc changes, the rows'
    versions do not."""
    before = api.run_view(world.store, "tablero")
    versions = {row["export_id"]: row["version"] for row in _rows(before)}
    assert versions and all(versions.values())
    world.save("ViewDoc", "tablero", {**TABLERO, "title": "Tablero renamed"})
    after = api.run_view(world.store, "tablero")
    assert after["revision"] != before["revision"]
    assert {row["export_id"]: row["version"] for row in _rows(after)} == versions
    item = next(row for row in _rows(after) if row["export_id"] == "Item:i1")
    payload = {"title": "I1 edited", "status": "open", "owner": "ana", "stage": "Stage:open", "depends_on": []}
    api.apply_batch(world.store, [{"id": "Item:i1", "action": "update", "payload": payload, "expected_version": item["version"]}], world.py)
    moved = next(row for row in _rows(api.run_view(world.store, "tablero")) if row["export_id"] == "Item:i1")
    assert moved["version"] != item["version"]


def _view_with_edges(world: World, name: str, edges: list[dict]) -> dict:
    section = {"key": "cards", "select": {"model": "Item"}, "fields": ["title", "status", "owner"], "edges": edges}
    world.doc("ViewDoc", name, {"id": name, "name": name, "title": name, "sections": [section]})
    return api.run_view(world.store, name)


def _plain_rows(result: dict) -> dict[str, dict]:
    return {row["name"]: row for row in result["sections"]["cards"]["rows"]}


def test_edges_with_fields_bring_each_neighbour_as_export_id_version_and_fields(world: World) -> None:
    edges = [
        {"relation": "depends_on", "direction": "out", "as": "depends_on", "fields": ["title", "status", "owner"]},
        {"relation": "depends_on", "direction": "in", "as": "blocked_by", "fields": ["title"]},
        {"relation": "item", "direction": "in", "as": "receipts", "fields": ["title", "kind"]},
    ]
    result = _view_with_edges(world, "rich", edges)
    cards = _plain_rows(result)
    assert cards["i3"]["depends_on"] == [
        {"export_id": "Item:i1", "address": "st/Item/i1", "version": cards["i1"]["version"], "fields": {"title": "I1", "status": "open", "owner": "ana"}},
        {"export_id": "Item:i2", "address": "st/Item/i2", "version": cards["i2"]["version"], "fields": {"title": "I2", "status": "open", "owner": ""}},
    ]
    assert cards["i1"]["blocked_by"] == [
        {"export_id": "Item:i2", "address": "st/Item/i2", "version": cards["i2"]["version"], "fields": {"title": "I2"}},
        {"export_id": "Item:i3", "address": "st/Item/i3", "version": cards["i3"]["version"], "fields": {"title": "I3"}},
    ]
    [receipt] = cards["i1"]["receipts"]
    assert set(receipt) == {"export_id", "address", "version", "fields"}
    assert receipt["export_id"] == "Receipt:r1" and receipt["fields"] == {"title": "merged upstream", "kind": "evidence"}
    assert isinstance(receipt["version"], str) and receipt["version"]


def test_edges_without_fields_and_with_empty_fields_give_the_identical_id_output(world: World) -> None:
    plain = [
        {"relation": "depends_on", "direction": "out", "as": "depends_on"},
        {"relation": "depends_on", "direction": "in", "as": "blocked_by"},
        {"relation": "item", "direction": "in", "as": "receipts"},
    ]
    empty = [{**edge, "fields": []} for edge in plain]
    without = _view_with_edges(world, "plain", plain)
    with_empty = _view_with_edges(world, "plain-empty", empty)
    assert with_empty["sections"] == without["sections"]
    cards = _plain_rows(without)
    assert cards["i3"]["depends_on"] == ["Item:i1", "Item:i2"] and all(isinstance(n, str) for n in cards["i3"]["depends_on"])
    assert cards["i1"]["blocked_by"] == ["Item:i2", "Item:i3"] and cards["i1"]["receipts"] == ["Receipt:r1"]


def test_a_neighbour_field_outside_the_projection_is_read_from_the_document(world: World, monkeypatch: pytest.MonkeyPatch) -> None:
    from sldb.views import view_reading

    edges = [{"relation": "item", "direction": "in", "as": "receipts", "fields": ["title", "kind", "note"]}]
    wanted_seen: list = []
    original = view_reading.load_runtime_documents_for

    def spy(store_path, resolver, wanted, include_linked=False):
        wanted_seen.extend(wanted)
        return original(store_path, resolver, wanted, include_linked=include_linked)

    monkeypatch.setattr(view_reading, "load_runtime_documents_for", spy)
    cards = _plain_rows(_view_with_edges(world, "receipt-fields", edges))
    [receipt] = cards["i1"]["receipts"]
    assert receipt["fields"] == {"title": "merged upstream", "kind": "evidence", "note": None}
    assert any(wanted[2] == "r1" for wanted in wanted_seen)


def test_the_revision_and_neighbour_version_move_when_a_neighbour_document_moves(world: World) -> None:
    edges = [{"relation": "item", "direction": "in", "as": "receipts", "fields": ["kind"]}]
    first = _view_with_edges(world, "receipt-revision", edges)
    assert api.run_view(world.store, "receipt-revision")["revision"] == first["revision"]
    [before] = _plain_rows(first)["i1"]["receipts"]
    assert before["fields"] == {"kind": "evidence"}
    world.save("Receipt", "r1", {"title": "merged upstream", "item": "Item:i1", "kind": "reviewed"})
    moved = api.run_view(world.store, "receipt-revision")
    [after] = _plain_rows(moved)["i1"]["receipts"]
    assert moved["revision"] != first["revision"]
    assert after["fields"] == {"kind": "reviewed"} and after["version"] != before["version"]


def test_an_edges_entry_with_blank_fields_is_refused_on_write(world: World) -> None:
    edges = [{"relation": "depends_on", "direction": "out", "as": "depends_on", "fields": [""]}]
    section = {"key": "cards", "select": {"model": "Item"}, "edges": edges}
    with pytest.raises(Exception, match="fields"):
        world.doc("ViewDoc", "bad-fields", {"id": "bad-fields", "name": "bad-fields", "title": "Bad", "sections": [section]})
    assert not api.doc_exists(world.store, "ViewDoc/bad-fields")


COMPUTED_VIEW = {
    "id": "computed", "name": "computed", "title": "Computed",
    "sections": [{"key": "tagged", "select": {"model": "Tagged"}, "fields": ["title", "checks"],
                  "computed": [{"name": "owner", "tag_prefix": "owner:"}, {"name": "closed", "expr": 'status = "done" and nonempty(checks)'}],
                  "order": [{"field": "checks", "order": ["lint", "tests", "review"]}]}],
}


def _tagged_rows(world: World) -> dict[str, dict]:
    world.doc("Tagged", "t1", {"title": "T1", "status": "done", "tags": ["area:ui", "owner:ana"], "checks": ["zeta", "review", "lint", "alpha", "tests"]})
    world.doc("Tagged", "t2", {"title": "T2", "status": "open", "tags": ["area:ui"], "checks": []})
    world.doc("ViewDoc", "computed", COMPUTED_VIEW)
    return {row["name"]: row["fields"] for row in api.run_view(world.store, "computed")["sections"]["tagged"]["rows"]}


def test_a_computed_field_gives_a_tag_value_by_prefix_and_none_without_the_tag(world: World) -> None:
    rows = _tagged_rows(world)
    assert rows["t1"]["owner"] == "ana" and rows["t2"]["owner"] is None


def test_a_computed_expression_is_whether_the_rules_language_predicate_holds_on_the_row(world: World) -> None:
    rows = _tagged_rows(world)
    assert rows["t1"]["closed"] is True and rows["t2"]["closed"] is False


def test_an_ordered_list_comes_in_the_declared_order_then_the_rest_sorted(world: World) -> None:
    rows = _tagged_rows(world)
    assert rows["t1"]["checks"] == ["lint", "tests", "review", "alpha", "zeta"] and rows["t2"]["checks"] == []


def test_a_section_without_computed_or_order_gives_the_same_rows_as_before(world: World) -> None:
    world.doc("Tagged", "t1", {"title": "T1", "status": "done", "tags": ["owner:ana"], "checks": ["b", "a"]})
    world.doc("ViewDoc", "plain", {"id": "plain", "name": "plain", "title": "Plain", "sections": [{"key": "s", "select": {"model": "Tagged"}, "fields": ["title", "checks"]}]})
    assert api.run_view(world.store, "plain")["sections"]["s"]["rows"][0]["fields"] == {"title": "T1", "checks": ["b", "a"]}


@pytest.mark.parametrize("computed, message", [
    ({"name": "bad", "expr": "status = = 1"}, "expr does not parse"),
    ({"name": "both", "tag_prefix": "owner:", "expr": 'status = "x"'}, "exactly one of tag_prefix and expr"),
    ({"name": "", "tag_prefix": "owner:"}, "needs a name"),
])
def test_a_view_with_an_invalid_computed_field_is_refused_on_write(world: World, computed: dict, message: str) -> None:
    view = {"id": "bad", "name": "bad", "title": "Bad", "sections": [{"key": "s", "select": {"model": "Tagged"}, "computed": [computed]}]}
    with pytest.raises(SLDBValidationError, match=message):
        world.doc("ViewDoc", "bad", view)


NESTED_VIEW = {
    "id": "nested", "name": "nested", "title": "Nested",
    "sections": [
        {"key": "stages", "select": {"model": "Stage"}, "fields": ["title"]},
        {"key": "items", "select": {"model": "Item"}, "fields": ["title"], "within": {"section": "stages", "by": "stage"}},
        {"key": "receipts", "select": {"model": "Receipt"}, "fields": ["kind"], "within": {"section": "items", "relation": "item"}},
    ],
}


def test_nested_rows_go_inside_their_parent_and_a_row_without_parent_stays_in_orphans(world: World) -> None:
    world.doc("Item", "i5", {"title": "I5", "status": "open", "owner": "ana", "stage": "Stage:limbo", "depends_on": []})
    world.doc("ViewDoc", "nested", NESTED_VIEW)
    sections = api.run_view(world.store, "nested")["sections"]
    stages = {row["name"]: [item["name"] for item in row["items"]] for row in sections["stages"]["rows"]}
    assert stages == {"done": ["i4"], "open": ["i1", "i2"], "review": ["i3"]}
    assert sections["items"]["within"] == "stages" and [row["name"] for row in sections["items"]["orphans"]] == ["i5"]


def test_a_section_within_a_nested_section_joins_by_relation_and_ends_up_in_the_parent_rows(world: World) -> None:
    world.doc("ViewDoc", "nested", NESTED_VIEW)
    sections = api.run_view(world.store, "nested")["sections"]
    open_items = {item["name"]: item for row in sections["stages"]["rows"] for item in row["items"]}
    assert [r["name"] for r in open_items["i1"]["receipts"]] == ["r1"] and open_items["i2"]["receipts"] == []
    assert sections["receipts"] == {"within": "items", "orphans": []}


def test_the_revision_moves_when_a_document_of_a_nested_section_moves(world: World) -> None:
    world.doc("ViewDoc", "nested", NESTED_VIEW)
    before = api.run_view(world.store, "nested")["revision"]
    world.save("Receipt", "r1", {"title": "merged upstream", "item": "Item:i1", "kind": "other"})
    assert api.run_view(world.store, "nested")["revision"] != before


@pytest.mark.parametrize("sections, message", [
    ([{"key": "a", "select": {"model": "Item"}, "within": {"section": "zz", "by": "stage"}}], "not another section"),
    ([{"key": "a", "select": {"model": "Item"}, "within": {"section": "a", "by": "stage"}}], "not another section"),
    ([{"key": "a", "select": {"model": "Stage"}, "within": {"section": "b", "by": "x"}}, {"key": "b", "select": {"model": "Item"}, "within": {"section": "a", "by": "stage"}}], "cycle"),
    ([{"key": "a", "select": {"model": "Stage"}}, {"key": "b", "select": {"model": "Item"}, "group_by": "status", "within": {"section": "a", "by": "stage"}}], "has no group_by"),
    ([{"key": "a", "select": {"model": "Stage"}}, {"key": "b", "select": {"model": "Item"}, "within": {"section": "a", "by": "stage", "relation": "x"}}], "exactly one of by and relation"),
])
def test_a_view_with_an_invalid_within_is_refused_on_write(world: World, sections: list, message: str) -> None:
    with pytest.raises(SLDBValidationError, match=message):
        world.doc("ViewDoc", "bad", {"id": "bad", "name": "bad", "title": "Bad", "sections": sections})


def test_a_view_handed_in_is_run_without_being_stored(world: World) -> None:
    """A package runs the ViewDoc it ships, even over a store holding another one of that name."""
    stored = api.run_view(world.store, "tablero")
    other = {**TABLERO, "sections": [TABLERO["sections"][1]]}
    for view in (TABLERO, api.ViewDoc.model_validate(TABLERO)):
        given = api.run_view(world.store, view)
        assert given["sections"] == stored["sections"] and given["params"] == stored["params"]
    mine = api.run_view(world.store, other, {"owner": "bo"})
    assert list(mine["sections"]) == ["mine"] and [r["name"] for r in mine["sections"]["mine"]["rows"]] == ["i3"]
    assert api.run_view(world.store, "tablero")["sections"].keys() == stored["sections"].keys()
    assert mine["revision"] != stored["revision"]


def test_transitions_gates_merge_holding_blocked_and_waiting_in_the_declared_order(world: World) -> None:
    """`gates: gates` gives one gate per relation, in the order of `relation`: the holding edge,
    else the blocked one, else the waiting one; plus `gates_holding` and `gates_total`."""
    world.doc("RelationTypeDoc", "rt-skips", {"title": "skips", "name": "skips_to", "source_types": ["Stage"], "target_types": ["Stage"], "description": "A shortcut."})
    world.doc("RelationDoc", "e-skip", {"title": "skip", "source_id": "Stage:open", "target_id": "Stage:done", "relation_type": "skips_to", "condition": 'owner = "nobody"'})
    section = {"key": "cards", "select": {"model": "Item", "where": 'status = "open"'}, "fields": ["title"], "rules": ["owned"],
               "transitions": {"from_field": "stage", "relation": ["skips_to", "moves_to"], "gates": "gates"}}
    world.doc("ViewDoc", "gated", {"id": "gated", "name": "gated", "title": "Gated", "sections": [section]})
    cards = _cards_of(api.run_view(world.store, "gated"), "cards")
    assert [(g["relation_type"], g["target"], g["holds"], g["condition"]) for g in cards["i1"]["gates"]] == [
        ("skips_to", "done", False, 'owner = "nobody"'), ("moves_to", "review", True, 'status = "open"')]
    assert (cards["i1"]["gates_holding"], cards["i1"]["gates_total"]) == (1, 2)
    skip, move = cards["i2"]["gates"]
    assert (move["holds"], move["summary"], [f["code"] for f in move["findings"]]) == (False, "needs an owner", ["rules/owned"])
    assert (skip["holds"], skip["summary"]) == (False, "")
    assert (cards["i2"]["gates_holding"], cards["i2"]["gates_total"]) == (0, 2)
    assert "gates" not in _cards(api.run_view(world.store, "tablero"))["i1"]


def test_transitions_gates_must_name_a_row_key() -> None:
    from sldb.models.notation.view_section_transitions import normalize_transitions

    assert normalize_transitions({"from_field": "stage", "relation": "moves_to", "gates": "gates"})["gates"] == "gates"
    with pytest.raises(ValueError, match="transitions.gates"):
        normalize_transitions({"from_field": "stage", "relation": "moves_to", "gates": "two words"})


def _cards_of(result: dict, key: str) -> dict[str, dict]:
    return {row["name"]: row for row in result["sections"][key]["rows"]}


def test_a_gate_summary_skips_findings_without_text():
    from sldb.views.view_gates import row_gates

    edge = {"relation": "moves_to", "target": "st/Stage/review", "metadata": {}, "findings": [{"what": ""}, {"what": "needs an owner | detail"}]}
    [gate] = row_gates({"blocked": [edge]}, ["moves_to"], "gates")["gates"]
    assert gate["summary"] == "needs an owner"
