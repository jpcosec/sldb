"""The executor over the edge index's _out/_in maps, without networkx."""

from __future__ import annotations

from sldb.store.graph import StructuredQuery, execute_query
from sldb.store.edge_index.edge_index import EdgeIndex
from sldb.store.models import EdgeNodeRecord, EdgeRecord


def _index() -> EdgeIndex:
    nodes = {
        "st/TaskDoc": EdgeNodeRecord(id="st/TaskDoc", node_type="sldb_model"),
        "st/TaskDoc/001": EdgeNodeRecord(id="st/TaskDoc/001", node_type="TaskDoc", semantics={"name": "001", "path": "a.md"}),
        "st/TaskDoc/001#s": EdgeNodeRecord(id="st/TaskDoc/001#s", node_type="sldb_section"),
        "se/domain.workflow.task": EdgeNodeRecord(id="se/domain.workflow.task", node_type="semantic_tag", facets={"source": {"producer": "sldb"}}),
    }
    edges = [
        EdgeRecord(source="st/TaskDoc", target="st/TaskDoc/001", relation="has_document"),
        EdgeRecord(source="st/TaskDoc/001", target="st/TaskDoc/001#s", relation="has_section"),
        EdgeRecord(source="st/TaskDoc/001", target="se/domain.workflow.task", relation="tagged_as"),
    ]
    return EdgeIndex(nodes=nodes, edges=edges)


def _ids(query) -> list[str]:
    return [n.id for n in execute_query(_index(), query)]


def test_descendant_scope_reaches_all_nodes_except_the_root():
    query = StructuredQuery.model_validate({"scope": {"descendant_of": "st/TaskDoc"}})
    assert _ids(query) == ["se/domain.workflow.task", "st/TaskDoc/001", "st/TaskDoc/001#s"]


def test_identity_filter_narrows_by_node_type():
    query = StructuredQuery.model_validate({"scope": {"descendant_of": "st/TaskDoc"}, "filters": [{"facet": "identity", "where": 'node_type = "sldb_section"'}]})
    assert _ids(query) == ["st/TaskDoc/001#s"]


def test_ancestor_scope_and_semantics_filter():
    query = StructuredQuery.model_validate({"scope": {"ancestor_of": "st/TaskDoc/001#s"}, "filters": [{"facet": "semantics", "where": 'name = "001"'}]})
    assert _ids(query) == ["st/TaskDoc/001"]


def test_prefix_scope_finds_tag_nodes():
    query = StructuredQuery.model_validate({"scope": {"node_id_prefix": "se/"}})
    assert _ids(query) == ["se/domain.workflow.task"]


def test_source_facet_is_filterable():
    query = StructuredQuery.model_validate({"filters": [{"facet": "source", "where": 'producer = "sldb"'}]})
    assert _ids(query) == ["se/domain.workflow.task"]


def test_relation_filter_honors_direction():
    query = StructuredQuery.model_validate({"scope": {"node_id_prefix": "st/TaskDoc/"}, "relations": [{"direction": "incoming"}]})
    [node] = [n for n in execute_query(_index(), query) if n.id == "st/TaskDoc/001"]
    assert [e.relation for e in node.edges] == ["has_document"]
