"""`sldb.api` edge index: per-document shards on the hash chain, read through one door.

Covers: every write keeps its own shard current and touches no other document's; an untracked
document loses its shard; relation types, relations and anchors become nodes and edges, not
document nodes; cross-document rules (inherited condition and axis, reverse edges, orphans)
apply on read and are reported, not stored; `exclude_tags` is the reader's; a linked store's
documents come back qualified by the link's name; `init_relations` is idempotent.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

import sldb.api as api
from sldb.store.io import index_db
from sldb.store.io.shards import delete_shard, shard_exists, shard_rev
from sldb.store.layout import edges_model_shard_path, edges_shard_path, edges_store_shard_path

MODULE = "sldb_edges_test_models"
MODELS = '''from pydantic import Field
from sldb.models.structured_doc import StructuredNLDoc


class Table(StructuredNLDoc):
    __semantics__ = {"type": ["restaurant", "table"]}
    __template__ = "# ⸢rev•title⸥\\n\\nCapacity: ⸢rev•capacity⸥\\n\\n## Notes\\n\\n⸢rev,markdown•notes⸥"
    title: str = Field(description="Title.")
    capacity: int = Field(description="Seats.")
    notes: str = Field(default="", description="Notes.")


class Booking(StructuredNLDoc):
    __template__ = "# ⸢rev•title⸥\\n\\nSize: ⸢rev•party_size⸥"
    title: str = Field(description="Title.")
    party_size: int = Field(description="People.")


class Move(StructuredNLDoc):
    __semantics__ = {"type": ["pron", "move"]}
    __template__ = "# ⸢rev•title⸥"
    title: str = Field(description="Title.")


class Alias(StructuredNLDoc):
    __semantics__ = {"type": ["knowledge", "anchor"]}
    __template__ = "# ⸢rev•symbol⸥\\n\\nRef: ⸢rev•ref⸥"
    symbol: str = Field(description="Word.")
    ref: str = Field(description="What it names.")
'''


class EdgeWorld:
    """A store prepared for relations, with the models above registered."""

    def __init__(self, base: Path, name: str = "world") -> None:
        self.root, self.py = base / name, str(base)
        self.root.mkdir()
        self.store = api.init_store(self.root).store_path
        for model in ("Table", "Booking", "Move", "Alias"):
            api.add_model(self.store, f"{MODULE}:{model}", self.py)
        api.init_relations(self.store, self.py)

    def create(self, model: str, name: str, payload: dict) -> None:
        api.create_document(self.store, model, self.root / f"{name}.md", payload, name, self.py)

    def relation_type(self, name: str, source: list[str], target: list[str], **extra) -> None:
        payload = {"title": name, "name": name, "direction": "directed", "cardinality": "many_to_many", "axis": "WHERE", "source_types": source, "target_types": target, "condition": "", "description": f"{name}."}
        self.create("RelationTypeDoc", f"rt-{name}", {**payload, **extra})

    def relation(self, name: str, src: str, tgt: str, rtype: str, condition: str = "", **extra) -> None:
        self.create("RelationDoc", name, {"title": name, "source_id": src, "target_id": tgt, "relation_type": rtype, "condition": condition, "notes": "", **extra})


@pytest.fixture
def world(tmp_path: Path) -> EdgeWorld:
    sys.modules.pop(MODULE, None)
    (tmp_path / f"{MODULE}.py").write_text(MODELS, encoding="utf-8")
    w = EdgeWorld(tmp_path)
    w.create("Table", "t12", {"title": "Table 12", "capacity": 6, "notes": "By the window."})
    w.create("Table", "t14", {"title": "Table 14", "capacity": 8, "notes": ""})
    w.create("Booking", "b1", {"title": "Ana", "party_size": 6})
    w.relation_type("assigned_to", ["Booking"], ["Table"], cardinality="many_to_one", condition="capacity >= {party_size}")
    w.relation("b1-t12", "Booking:b1", "Table:t12", "assigned_to")
    return w


def _pairs(edges) -> list[tuple[str, str]]:
    return [(e.target, e.relation) for e in edges]


def test_a_write_leaves_a_shard_per_document_model_and_store(world: EdgeWorld):
    assert shard_exists(edges_shard_path(world.store, "Table", "t12"))
    assert shard_exists(edges_model_shard_path(world.store, "Table"))
    assert shard_exists(edges_store_shard_path(world.store))
    assert api.load_edge_index(world.store).stale == []


def test_structural_edges_and_typed_nodes(world: EdgeWorld):
    assert ("st/Table/t12", "has_document") in _pairs(api.edges_from(world.store, "st/Table"))
    assert ("st/Table/t12#table-12/notes", "has_section") in _pairs(api.edges_from(world.store, "Table:t12"))
    assert ("se/type.restaurant.table", "tagged_as") in _pairs(api.edges_from(world.store, "Table:t12", "tagged_as"))
    assert api.edge_node(world.store, "Table:t12").node_type == "Table"
    assert [n.id for n in api.edge_nodes_of_type(world.store, "Booking")] == ["st/Booking/b1"]
    field = api.edge_node(world.store, "st/Table/@capacity")
    assert field.node_type == "sldb_field" and field.semantics["kind"] == "integer"
    assert [e.source for e in api.edges_to(world.store, "st/Table", "has_model")] == ["st"]


def test_a_relation_doc_is_an_edge_that_inherits_from_its_type(world: EdgeWorld):
    [edge] = api.edges_from(world.store, "Booking:b1", "assigned_to")
    assert (edge.source, edge.target) == ("st/Booking/b1", "st/Table/t12")
    assert edge.metadata == {"origin": "relation_doc", "relation_doc": "b1-t12", "condition": "capacity >= {party_size}", "axis": "WHERE"}
    assert api.edges_to(world.store, "Table:t12", "assigned_to") == [edge]
    assert api.edge_node(world.store, "RelationDoc:b1-t12") is None
    applies = api.edges_from(world.store, "st/RelationTypeDoc/assigned_to")
    assert _pairs(applies) == [("st/Booking", "applies_to_source"), ("st/Table", "applies_to_target")]
    assert api.check_edges(world.store).ok


def test_editing_one_document_rewrites_only_its_shard(world: EdgeWorld):
    shards = {name: edges_shard_path(world.store, model, name) for model, name in (("Table", "t12"), ("Table", "t14"), ("Booking", "b1"), ("RelationDoc", "b1-t12"))}
    before = {name: shard_rev(path) for name, path in shards.items()}
    old_hash = api.edge_node(world.store, "Table:t14").semantics["hash_c"]
    api.save_document_payload(world.store, "Table", "t14", {"title": "Table 14", "capacity": 10, "notes": ""}, world.py)
    after = {name: shard_rev(path) for name, path in shards.items()}
    assert [name for name in shards if before[name] != after[name]] == ["t14"]
    assert api.edge_node(world.store, "Table:t14").semantics["hash_c"] not in ("", old_hash)
    assert api.load_edge_index(world.store).stale == []
    assert api.rebuild_edges(world.store, world.py).docs_written == 0


def test_untracking_a_document_drops_its_shard_and_reports_the_orphan(world: EdgeWorld):
    api.untrack_document(world.store, "t12", world.py)
    assert not shard_exists(edges_shard_path(world.store, "Table", "t12"))
    assert api.edge_node(world.store, "Table:t12") is None
    assert api.edges_from(world.store, "Booking:b1", "assigned_to") == []
    assert api.check_edges(world.store).errors == ["relation 'b1-t12': target 'Table:t12' is not a tracked document"]


def test_problem_details_structure_each_problem(world: EdgeWorld):
    world.relation("orphan", "Booking:b1", "Table:nowhere", "assigned_to")
    api.untrack_document(world.store, "t12", world.py)
    index = api.load_edge_index(world.store)
    assert len(index.problems) == 2
    assert len(index.problem_details) == len(index.problems)
    assert [d.detail for d in index.problem_details] == index.problems
    assert {d.kind for d in index.problem_details} == {"endpoint-not-a-node"}
    assert sorted(d.document for d in index.problem_details) == ["RelationDoc:b1-t12", "RelationDoc:orphan"]
    reread = api.EdgeIndex.model_validate(index.model_dump(exclude={"problem_details"}))
    assert reread.problem_details == index.problem_details


def test_a_relation_doc_may_cite_from_a_versioned_file_path(world: EdgeWorld):
    """`file:<path>` is an endpoint kind of its own (`file:<path>`), not a document:
    the edge is not reported as naming an untracked document, whatever document class the
    type names for its source, and it reads back from both ends."""
    (world.root / "src").mkdir()
    (world.root / "src" / "code.py").write_text("x = 1\n", encoding="utf-8")
    world.relation_type("cited_by", ["sldb_document"], ["Table"])
    world.relation("code-t12", "file:src/code.py", "Table:t12", "cited_by")
    [edge] = api.edges_to(world.store, "Table:t12", "cited_by")
    assert (edge.source, edge.target) == ("file:src/code.py", "st/Table/t12")
    assert api.edges_from(world.store, "file:src/code.py", "cited_by") == [edge]
    node = api.edge_node(world.store, "file:src/code.py")
    assert node is not None and node.node_type == "file" and node.semantics == {"path": "src/code.py"}
    index = api.load_edge_index(world.store)
    assert index.problems == [] and api.check_edges(world.store).ok


def test_undirected_types_read_both_ways_and_bad_classes_are_reported(world: EdgeWorld):
    world.relation_type("near", ["Table"], ["Table"], direction="undirected")
    world.relation("t12-t14", "Table:t12", "Table:t14", "near")
    [back] = api.edges_from(world.store, "Table:t14", "near")
    assert back.target == "st/Table/t12" and back.metadata["reverse"] is True
    world.relation("b1-near", "Booking:b1", "Table:t14", "near")
    errors = api.check_edges(world.store).errors
    assert any("source class 'Booking' not in source_types ['Table']" in e for e in errors)


def test_exclude_tags_is_the_readers_choice(world: EdgeWorld):
    world.create("Move", "m1", {"title": "a move"})
    assert api.edge_node(world.store, "Move:m1") is not None
    hidden = api.load_edge_index(world.store, exclude_tags=["type.pron.move"])
    assert hidden.node("Move:m1") is None
    assert hidden.edges_from("st/Move", "has_document") == []
    assert hidden.node("se/type.pron.move") is not None


def test_anchors_name_what_their_ref_points_at(world: EdgeWorld):
    world.create("Alias", "mesa", {"symbol": "mesa", "ref": "model:Table"})
    world.create("Alias", "cupo", {"symbol": "cupo", "ref": "(field Table capacity)"})
    assert _pairs(api.edges_from(world.store, "anchor:mesa")) == [("st/Table", "names")]
    assert _pairs(api.edges_from(world.store, "anchor:cupo")) == [("st/Table/@capacity", "names")]
    assert api.edge_node(world.store, "Alias:mesa") is None


def test_linked_store_documents_come_back_qualified(world: EdgeWorld, tmp_path: Path):
    other = EdgeWorld(tmp_path, "other")
    other.create("Table", "t99", {"title": "Table 99", "capacity": 2, "notes": ""})
    api.link_store(world.store, other.store, "annex")
    world.relation("b1-t99", "Booking:b1", "annex:Table:t99", "assigned_to")
    index = api.load_edge_index(world.store)
    assert index.node("annex:Table:t99").semantics["store"] == "annex"
    assert "annex:st/Table/t99" in [e.target for e in index.edges_from("annex:st/Table", "has_document")]  # AD05: its own store's model
    assert [e.target for e in index.edges_from("Booking:b1", "assigned_to")] == ["st/Table/t12", "annex:st/Table/t99"]
    assert api.load_edge_index(world.store, include_linked=False).node("annex:Table:t99") is None


def test_check_edges_tells_own_stale_from_linked_by_owner_not_by_colons(world: EdgeWorld, tmp_path: Path):
    """A document name with ':' made the colon count cross own and linked stale ids."""
    other = EdgeWorld(tmp_path, "other")
    other.create("Table", "x:y", {"title": "Theirs", "capacity": 2, "notes": ""})
    api.link_store(world.store, other.store, "annex")
    world.create("Table", "p:q", {"title": "Mine", "capacity": 2, "notes": ""})
    delete_shard(edges_shard_path(other.store, "Table", "x:y"))
    delete_shard(edges_shard_path(world.store, "Table", "p:q"))
    report = api.check_edges(world.store, include_linked=True)
    assert report.stale == ["Table:p:q"] and report.linked_stale == ["annex:Table:x:y"]
    assert api.check_edges(world.store, include_linked=False).stale == ["Table:p:q"]


def test_reading_a_linked_store_never_writes_its_index(world: EdgeWorld, tmp_path: Path, monkeypatch):
    """Composing with links marked the linked store's stale documents dirty, persisting into its
    index: a write transaction on a store only read, which made its own writers wait."""
    from sldb.store import documents_dirty
    other = EdgeWorld(tmp_path, "other")
    other.create("Table", "x", {"title": "Theirs", "capacity": 2, "notes": ""})
    api.link_store(world.store, other.store, "annex")
    world.create("Table", "p", {"title": "Mine", "capacity": 2, "notes": ""})
    delete_shard(edges_shard_path(other.store, "Table", "x"))
    delete_shard(edges_shard_path(world.store, "Table", "p"))
    marked: list[Path] = []
    monkeypatch.setattr(documents_dirty, "mark", lambda s_path, model, name: marked.append(Path(s_path).resolve()))
    assert api.check_edges(world.store, include_linked=True).linked_stale == ["annex:Table:x"]
    assert Path(other.store).resolve() not in marked and Path(world.store).resolve() in marked


def test_init_relations_is_idempotent(world: EdgeWorld):
    report = api.init_relations(world.store, world.py)
    assert (report.models_added, report.types_written, report.predicates_added) == ([], [], [])
    assert (world.root / "sldb" / "relation_types" / "tagged_as.md").exists()
    assert "st/RelationTypeDoc/has_document" in [n.id for n in api.edge_nodes_of_type(world.store, "relation_type")]


def test_cli_edges_uses_the_api(world: EdgeWorld, capsys):
    from sldb.cli import main as cli_main

    assert cli_main(["edges", "show", "Booking:b1", "--relation", "assigned_to", "--store", str(world.store)]) == 0
    assert '"target": "st/Table/t12"' in capsys.readouterr().out
    assert cli_main(["edges", "check", "--store", str(world.store)]) == 0
    assert cli_main(["edges", "rebuild", "--store", str(world.store), "--pythonpath", world.py]) == 0
    assert "0 shard(s) written" in capsys.readouterr().out
    world.relation("orphan", "Booking:b1", "Table:nowhere", "assigned_to")
    assert cli_main(["edges", "check", "--store", str(world.store)]) == 1
    assert cli_main(["help", "edges"]) == 0


def test_store_changes_keeps_the_incoming_edges_of_a_stale_document(world: EdgeWorld):
    """A stale document has no node, so the composed index drops its incoming edges as
    dangling; the read-only changes report still names who points at it."""
    api.mark_document_stale(world.store, "Table", "t12")
    assert api.edges_to(world.store, "Table:t12", "assigned_to") == []
    changes = api.store_changes(world.store, pythonpath=world.py)
    assert "Table:t12" in changes["stale"]
    incoming = changes["incoming_edges"]["Table:t12"]
    assert [(e["source"], e["target"], e["relation"]) for e in incoming] == [("st/Booking/b1", "st/Table/t12", "assigned_to")]


def test_a_hand_edit_reaches_the_index_through_stores_update(world: EdgeWorld, monkeypatch):
    others = {name: shard_rev(edges_shard_path(world.store, "Table", name)) for name in ("t14",)}
    old_hash = api.edge_node(world.store, "Table:t12").semantics["hash_c"]
    path = world.root / "t12.md"
    path.write_text(path.read_text(encoding="utf-8").replace("By the window.", "By the door."), encoding="utf-8")
    # A fresh process, as a reader of the store would be: this process memoizes its stale check.
    # SLDB_TRUST_CHAIN=1 skips the sweep that absorbs a hand edit on open, so the edit stays stale.
    import json as _json
    import os as _os
    import subprocess as _subprocess
    import sys as _sys

    def _fresh_stale() -> list[str]:
        src = _os.pathsep.join([str(Path(__file__).resolve().parents[4] / "components"), str(Path(__file__).resolve().parents[4] / "bases")])
        env = {**_os.environ, "PYTHONPATH": _os.pathsep.join([src, world.py]), "SLDB_TRUST_CHAIN": "1"}
        done = _subprocess.run([_sys.executable, "-c", "import json; from sldb.stores.edge_reading import load_edge_index; import sys; print(json.dumps(load_edge_index(sys.argv[1], include_linked=False).stale))", str(world.store)], capture_output=True, text=True, env=env, check=True)
        return _json.loads(done.stdout.strip().splitlines()[-1])

    assert _fresh_stale() == ["Table:t12"]
    monkeypatch.setenv("SLDB_TRUST_CHAIN", "1")
    assert api.rebuild_edges(world.store, world.py).docs_written == 0
    assert _fresh_stale() == ["Table:t12"]
    monkeypatch.delenv("SLDB_TRUST_CHAIN")
    # The texts that accompany `stale` name the operation that resolves a hand edit.
    description = api.EdgeIndex.model_fields["stale"].description
    assert "`sldb stores update` (update_store_indexes) brings them current" in description
    assert "only rebuilds shards from the hashes the store already recorded" in description
    assert "`update_store_indexes` (`sldb stores update`) brings them current" in api.load_edge_index.__doc__
    from sldb.cli import alert_sink
    from sldb.cli.commands.edges import _report_findings

    reported = []
    monkeypatch.setattr(alert_sink, "report", reported.extend)
    from types import SimpleNamespace

    _report_findings(SimpleNamespace(stale=["Table:t12"], errors=[]))
    stale_alerts = [f for f in reported if f.code == "edges/stale"]
    assert stale_alerts and stale_alerts[0].what == "shard out of date (missing, built by another version, or the file changed outside sldb)"
    assert stale_alerts[0].fix == "sldb stores update"
    assert api.update_store_indexes(world.store, world.py).complete
    assert api.edge_node(world.store, "Table:t12").semantics["hash_c"] != old_hash
    assert shard_rev(edges_shard_path(world.store, "Table", "t14")) == others["t14"]
    assert api.load_edge_index(world.store).stale == []


def test_a_wiped_index_reads_as_stale_and_rebuild_brings_it_back(world: EdgeWorld):
    before = api.load_edge_index(world.store)
    index_db.drop_cache_kinds(world.store, ["edges", "edges_model"])  # what `.sldb_cache/edges/` held
    wiped = api.load_edge_index(world.store)
    assert "Table:t12" in wiped.stale and wiped.node("Table:t12") is None
    assert api.rebuild_edges(world.store, world.py).docs_written == len(wiped.stale)
    rebuilt = api.load_edge_index(world.store)
    assert rebuilt.stale == [] and rebuilt.nodes == before.nodes and rebuilt.edges == before.edges
    delete_shard(edges_shard_path(world.store, "Table", "t14"))  # one shard lost, its model's cache key intact
    assert api.load_edge_index(world.store).stale == ["Table:t14"]
    assert api.rebuild_edges(world.store, world.py).docs_written == 1
    assert api.load_edge_index(world.store).nodes == before.nodes


def test_a_relation_carries_free_attributes_to_its_edge(world: EdgeWorld):
    """spec2viz loses a class relation's multiplicities and roles, a transition's action."""
    world.create("Booking", "b2", {"title": "Luis", "party_size": 2})
    world.relation("b2-t14", "Booking:b2", "Table:t14", "assigned_to", attributes={"multiplicity": "1..*", "role": "guest"})
    edge = next(e for e in api.load_edge_index(world.store).edges_from("st/Booking/b2", "assigned_to"))
    assert edge.metadata["attributes"] == {"multiplicity": "1..*", "role": "guest"}
    plain = next(e for e in api.load_edge_index(world.store).edges_from("st/Booking/b1", "assigned_to"))
    assert "attributes" not in plain.metadata, "an edge without attributes keeps its shard"


def test_query_snapshot_runs_a_query_without_a_store(world: EdgeWorld, tmp_path: Path):
    from sldb.edges import graph as graph_api

    output = tmp_path / "snap.json"
    graph_api.snapshot_save(world.store, output, include_linked=False)
    query = graph_api.StructuredQuery(scope=graph_api.GraphScope(node_id_prefix="st/Table/t"))  # its documents (t12, t14), not its `@field` nodes
    assert sorted(n.id for n in graph_api.query_snapshot(graph_api.snapshot_load(output), query)) == sorted(n.id for n in graph_api.execute_query(world.store, query, include_linked=False))
    assert graph_api.Edge and graph_api.SystemIdentity
