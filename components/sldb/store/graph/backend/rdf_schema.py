"""Quads de esquema: clases de modelo, campos de referencia y el DAG semántico."""

from __future__ import annotations

from typing import Any

from sldb.store.edge_index.node_ids import bare, kind
from sldb.store.graph.backend.lazy_oxigraph import pyoxigraph
from sldb.store.graph.backend.rdf_iris import RDF_TYPE, RDFS_CLASS, RDFS_SUBCLASS_OF, SKOS_BROADER, SKOS_EXACT_MATCH, field_iri, model_iri, schema_graph_iri, tag_iri, vocab_iri
from sldb.store.graph.backend.rdf_literals import reference_fields


def _model_quads(ox: Any, node: Any, g: Any) -> list[Any]:
    nn = ox.NamedNode
    m = nn(model_iri(bare(node.id)))
    quads = [ox.Quad(m, nn(RDF_TYPE), nn(RDFS_CLASS), g)]
    for base in node.semantics.get("base_models") or ():
        quads.append(ox.Quad(m, nn(RDFS_SUBCLASS_OF), nn(model_iri(base)), g))
    for tag in node.semantics.get("semantic_tags") or ():
        quads.append(ox.Quad(m, nn(vocab_iri("modelTag")), nn(tag_iri(tag)), g))
    return quads


def _ref_field_quads(ox: Any, index: Any, g: Any) -> list[Any]:
    nn = ox.NamedNode
    fields = reference_fields(index.edges, getattr(index, "unresolved_references", ()))
    return [ox.Quad(nn(field_iri(f)), nn(RDF_TYPE), nn(vocab_iri("ReferenceField")), g) for f in sorted(fields)]


def _tag_edge_quads(ox: Any, index: Any, g: Any) -> list[Any]:
    nn = ox.NamedNode
    quads: list[Any] = []
    for edge in index.edges:
        if edge.relation == "semantic_parent":
            quads.append(ox.Quad(nn(tag_iri(bare(edge.source))), nn(SKOS_BROADER), nn(tag_iri(bare(edge.target))), g))
        elif edge.relation == "semantic_equivalent":
            quads.append(ox.Quad(nn(tag_iri(bare(edge.source))), nn(SKOS_EXACT_MATCH), nn(tag_iri(bare(edge.target))), g))
    return quads


def schema_quads(index: Any, store_name: str = "local") -> list[Any]:
    """Quads de esquema para todo el índice."""
    ox = pyoxigraph()
    g = ox.NamedNode(schema_graph_iri(store_name))
    quads: list[Any] = []
    for node in index.nodes.values():
        if kind(node.id) == "model":
            quads.extend(_model_quads(ox, node, g))
    quads.extend(_ref_field_quads(ox, index, g))
    quads.extend(_tag_edge_quads(ox, index, g))
    return quads
