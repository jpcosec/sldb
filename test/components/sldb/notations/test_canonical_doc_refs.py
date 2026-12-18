"""AD10: a document's canonical address (`st/Model/name`) is valid wherever its export id
(`Model:name`) is: in a DocRef, in a declared reference field, and when resolving a view."""

from __future__ import annotations

import re
from pathlib import Path

import sldb.api as api
from sldb.models.notation.diagram_specs.base.doc_ref import DOC_REF_PATTERN
from sldb.store.doc_export_id import export_id_of
from test_notation_view_and_routes import _create_sample_spec_and_nodes, test_store  # noqa: F401  (fixture)


def test_a_doc_ref_takes_both_forms_and_the_canonical_reads_as_the_export_id() -> None:
    for ref in ("TaskDoc:task-x", "b:TaskDoc:task-x", "st/TaskDoc/task-x", "b:st/TaskDoc/task-x"):
        assert re.match(DOC_REF_PATTERN, ref), ref
    for ref in ("task-x", "st/TaskDoc", "st/TaskDoc/task-x/title", "sldb://document/TaskDoc:task-x"):
        assert not re.match(DOC_REF_PATTERN, ref), ref
    assert export_id_of("b:st/TaskDoc/task-x") == "b:TaskDoc:task-x"
    assert export_id_of("TaskDoc:task-x") == "TaskDoc:task-x"


def _canonical_spec(store_dir: Path) -> None:
    root = store_dir.parent
    api.create_document(store_dir, "RelationDoc", root / "sldb" / "specs" / "relations" / "rel2.md", {
        "title": "spec2.01-User__association__Order", "source_id": "st/SpecNodeDoc/spec1.User",
        "target_id": "st/SpecNodeDoc/spec1.Order", "relation_type": "association", "condition": "",
        "notes": "", "attributes": {"label": "canonical"},
    }, name="spec2.01-User__association__Order")
    api.create_document(store_dir, "SpecDoc", root / "sldb" / "specs" / "spec2.md", {
        "id": "spec2", "title": "Canonical Spec", "diagram_type": "class", "version": "1.0",
        "spec_path": "specs/shop2.yml", "sha256": "abcdef", "notation": "st/NotationDoc/demo-class",
        "nodes": ["st/SpecNodeDoc/spec1.User", "st/SpecNodeDoc/spec1.Order"], "category": "diagram",
        "nav": "", "summary": "", "style": {}, "description": "",
    }, name="spec2")
    api.rebuild_edges(store_dir)


def test_a_spec_written_with_canonical_refs_resolves_like_one_with_export_ids(test_store: Path) -> None:
    _create_sample_spec_and_nodes(test_store)
    _canonical_spec(test_store)
    view = api.resolve_view(test_store, "st/SpecDoc/spec2")
    assert view["spec"] == "SpecDoc:spec2"
    assert {n["doc"] for n in view["nodes"]} == {"SpecNodeDoc:spec1.User", "SpecNodeDoc:spec1.Order"}
    assert {(l["source"], l["target"]) for l in view["links"]} == {("SpecNodeDoc:spec1.User", "SpecNodeDoc:spec1.Order")}
    targets = {e.target for e in api.edges_from(test_store, "SpecDoc:spec2")}
    assert {"st/SpecNodeDoc/spec1.User", "st/SpecNodeDoc/spec1.Order"} <= targets


def test_a_projection_view_is_found_by_its_canonical_address(test_store: Path) -> None:
    _create_sample_spec_and_nodes(test_store)
    api.save_projection_view(test_store, "entities_view", {
        "id": "entities_view", "name": "entities_view", "title": "Entities", "notation": "NotationDoc:demo-class",
        "nodes": [{"model": "SpecNodeDoc", "where": ""}], "relations": [], "direction": "both",
        "layout": {}, "params": {}, "sections": [], "description": "",
    })
    assert api.evaluate_projection_view(test_store, "st/ViewDoc/entities_view")["nodes"]


def test_doc_node_id_reads_a_canonical_address_as_it_is():
    from sldb.api import doc_node_id, format_address, normalize_address

    for ref in ("ViewDoc:x", "st/ViewDoc/x", "b:st/ViewDoc/x"):
        assert doc_node_id(ref) == format_address(normalize_address(ref)) == doc_node_id(doc_node_id(ref))
    assert doc_node_id("b:ViewDoc:x") == "b:st/ViewDoc/x"
    assert doc_node_id("x") == "unresolved:doc/x"
