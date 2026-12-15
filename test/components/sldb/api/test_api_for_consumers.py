"""The pieces a consumer imports from `sldb.api` instead of sldb internals.

Each name is a thin wrapper of the internal it replaces, so every assertion compares against
that internal (or its defining module) rather than restating its behaviour.
"""

from __future__ import annotations

import json
import os

import pytest
from pydantic import Field

import sldb.api as api
from sldb.models.structured_doc import StructuredNLDoc
from sldb.api import (
    SLDBError,
    SLDBRuleViolationError,
    RelationTypeDoc,
    compose_document,
    document_contract_hash,
    extract_payload,
    extract_template_payload,
    forward_to_resident,
    graph_snapshot_networkx,
    index_generation,
    load_derived,
    model_contract_changed,
    model_semantic_tags,
    render_payload,
    resolve_model_ref,
    save_derived,
    save_graph_snapshot,
    split_markdown_nodes,
    store_project_root,
    unprepare_store,
    validate_document,
)
from sldb.core.ast import AST_Handler
from sldb.core.exceptions import SLDBError as CoreSLDBError
from sldb.core.exceptions import SLDBRuleViolationError as CoreSLDBRuleViolationError
from sldb.links.composer import compose_document as internal_compose_document
from sldb.models.relation_type_doc import RelationTypeDoc as InternalRelationTypeDoc
from sldb.core import template_payload
from sldb.runtime.validation import render_model_markdown, validate_model_input_roundtrip
from sldb.store.graph.graph_io import load_graph
from sldb.store.graph.language.contract_hash import contract_hash
from sldb.store.graph.snapshot import GraphSnapshot
from sldb.store.hashing import hash_fields_with_map
from sldb.store.io import index_db
from sldb.store.semantic_tags import flatten_model_semantics

PAYLOAD = {"title": "Broken login", "status": "open", "tags": ["auth"]}


class TicketDoc(StructuredNLDoc):
    """A model with TicketDoc's name and one field more: its contract moved."""

    __template__ = "# ⸢rev•title⸥\n"

    title: str = Field(description="Ticket title.")
    extra: str = Field(default="", description="Not in the registered model.")


def _ticket(api_store):
    return resolve_model_ref("sldb_api_test_models:TicketDoc", api_store.pythonpath)


def test_render_payload_is_render_model_markdown(api_store):
    model_type = _ticket(api_store)
    assert render_payload(model_type, PAYLOAD) == render_model_markdown(model_type, PAYLOAD)
    assert extract_payload(model_type, render_payload(model_type, PAYLOAD))["title"] == "Broken login"


def test_validate_document_is_validate_model_input_roundtrip(api_store):
    model_type = _ticket(api_store)
    markdown = render_payload(model_type, PAYLOAD)
    assert validate_document(model_type, markdown) == validate_model_input_roundtrip(model_type, markdown)
    assert validate_document(model_type, markdown)[0] is True


def test_extract_template_payload_is_core_extract_payload(api_store):
    model_type = _ticket(api_store)
    markdown = render_payload(model_type, PAYLOAD)
    template = model_type.__template__
    assert extract_template_payload(template, markdown) == template_payload.extract_payload(template, markdown)
    assert extract_template_payload(template, markdown)["title"] == PAYLOAD["title"]


def test_errors_and_relation_type_doc_are_the_internal_ones():
    assert api.SLDBError is CoreSLDBError
    assert api.SLDBRuleViolationError is CoreSLDBRuleViolationError
    assert issubclass(SLDBRuleViolationError, SLDBError)
    assert api.RelationTypeDoc is InternalRelationTypeDoc


def test_model_semantic_tags_and_store_project_root(api_store):
    assert model_semantic_tags(_ticket(api_store)) == flatten_model_semantics(_ticket(api_store))
    assert store_project_root(api_store.store) == api_store.root
    assert store_project_root(api.open_store(api_store.store)) == api_store.root


def test_compose_document_matches_the_internal_one(api_store, tmp_path):
    other = tmp_path / "other.md"
    other.write_text("# Other\n\nbody\n", encoding="utf-8")
    doc = tmp_path / "doc.md"
    doc.write_text("# Doc\n\n![[other]]\n", encoding="utf-8")
    assert compose_document(doc, api_store.store) == internal_compose_document(doc, api_store.store)


def _shape(nodes):
    return [(n.type, n.tag, n.content, _shape(n.children or [])) for n in nodes]


def test_split_markdown_nodes_matches_ast_handler():
    text = "# A\n\ntext\n"
    assert _shape(split_markdown_nodes(text)) == _shape(AST_Handler().split_nodes(text))


def test_document_contract_hash_matches_hash_fields_with_map_and_contract_hash(api_store):
    model_type = _ticket(api_store)
    markdown = render_payload(model_type, PAYLOAD)
    _, field_hashes = hash_fields_with_map(model_type, markdown)
    assert document_contract_hash(model_type, markdown) == contract_hash(model_type, field_hashes)


def test_model_contract_changed(api_store):
    assert not model_contract_changed(api_store.store, _ticket(api_store))
    assert not model_contract_changed(api_store.store, "TicketDoc")
    assert model_contract_changed(api_store.store, TicketDoc)
    assert not model_contract_changed(api_store.store, "NoSuchModel")


def test_index_generation_prepares_the_index_when_missing(api_store):
    unprepare_store(api_store.store)
    assert not index_db.is_built(api_store.store)
    generation = index_generation(api_store.store)
    assert isinstance(generation, int) and generation > 0
    assert index_db.is_built(api_store.store)
    assert index_generation(api_store.store) == generation


def test_save_graph_snapshot_writes_node_link_json(tmp_path):
    snapshot = GraphSnapshot(version="1.0", nodes=[], metadata={})
    target = tmp_path / "graph.json"
    save_graph_snapshot(snapshot, target)
    assert json.loads(target.read_text(encoding="utf-8"))["nodes"] == []
    assert load_graph(target).nodes == []
    with pytest.raises(TypeError):
        save_graph_snapshot(snapshot)


def test_graph_snapshot_networkx_matches_what_save_graph_snapshot_writes(tmp_path):
    from sldb.store.graph.node import KnowledgeNode

    node = KnowledgeNode.model_validate({
        "identity": {"node_id": "a", "node_type": "concept"},
        "edges": [{"relation_type": "rel", "target_id": "b", "metadata": {}}],
    })
    snapshot = GraphSnapshot(version="1.0", nodes=[node], metadata={})
    target = tmp_path / "graph.json"
    save_graph_snapshot(snapshot, target)
    payload = graph_snapshot_networkx(snapshot)
    assert payload == json.loads(target.read_text(encoding="utf-8"))
    assert payload["nodes"][0]["id"] == "a"
    assert payload["links"] == [{"relation": "rel", "metadata": {}, "source": "a", "target": "b"}]


def test_derived_payload_roundtrips_by_name_without_moving_the_generation(api_store):
    payload = {"nodes": [{"id": "a", "n": 1}], "fresh": True, "note": None}
    generation = index_generation(api_store.store)
    save_derived(api_store.store, "graph", payload)
    save_derived(api_store.store, "reflection", {"score": 3})
    assert load_derived(api_store.store, "graph") == payload
    assert load_derived(api_store.store, "reflection") == {"score": 3}
    assert load_derived(api_store.store, "missing") is None
    assert index_generation(api_store.store) == generation


def test_derived_payload_is_stale_once_the_generation_moves(api_store):
    save_derived(api_store.store, "graph", {"nodes": []})
    api.track_document_file(api_store.store, "TicketDoc", api_store.write_document("other", PAYLOAD), "other", api_store.pythonpath)
    assert load_derived(api_store.store, "graph") is None


def test_derived_payload_overwrites_and_rejects_non_serializable(api_store):
    save_derived(api_store.store, "graph", {"v": 1})
    save_derived(api_store.store, "graph", {"v": 2})
    assert load_derived(api_store.store, "graph") == {"v": 2}
    with pytest.raises(TypeError):
        save_derived(api_store.store, "bad", {"x": object()})
    assert load_derived(api_store.store, "bad") is None


def test_saving_a_derived_payload_writes_no_file_outside_the_index(api_store):
    def files():
        return {str(p.relative_to(api_store.root)) for p in api_store.root.rglob("*") if p.is_file()}

    before = files()
    save_derived(api_store.store, "graph", {"nodes": []})
    assert load_derived(api_store.store, "graph") == {"nodes": []}
    created = {name for name in files() - before if "index.sqlite" not in name}
    assert created == set()


def test_forward_to_resident_is_the_ports_client_and_none_without_a_store(tmp_path, monkeypatch):
    from sldb.ports.resident_client import forward

    from sldb.resident.client import forward as base_forward

    assert base_forward is forward
    monkeypatch.setenv("SLDB_NO_RESIDENT", "1")
    assert forward_to_resident("app", "app:main", [], str(tmp_path), [str(tmp_path)]) is None
    assert forward_to_resident("app", "app:main", [], None, []) is None
    assert os.environ["SLDB_NO_RESIDENT"] == "1"
