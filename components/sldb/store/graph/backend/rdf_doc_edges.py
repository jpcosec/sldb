"""Aristas y secciones de un documento en su proyección RDF."""

from __future__ import annotations

from typing import Any

from sldb.store.edge_index.node_ids import bare, kind
from sldb.store.graph.backend.rdf_iris import RDF_TYPE, doc_iri, field_iri, rel_iri, section_iri, tag_iri, unresolved_iri, vocab_iri
from sldb.store.graph.backend.rdf_literals import to_literal


def _edge_quad(ox: Any, s: Any, export_id: str, edge: Any, store_name: str) -> Any:
    nn = ox.NamedNode
    if edge.relation == "references" and edge.metadata.get("field") and kind(edge.target) == "document":
        return ox.Quad(s, nn(field_iri(edge.metadata["field"])), nn(doc_iri(bare(edge.target), store_name)), s)
    if edge.relation == "tagged_as":
        return ox.Quad(s, nn(vocab_iri("taggedAs")), nn(tag_iri(bare(edge.target))), s)
    if edge.relation == "has_section" and "#" in edge.target:
        return ox.Quad(s, nn(vocab_iri("hasSection")), nn(section_iri(export_id, edge.target.split("#", 1)[1], store_name)), s)
    if kind(edge.target) == "document":
        return ox.Quad(s, nn(rel_iri(edge.relation)), nn(doc_iri(bare(edge.target), store_name)), s)
    return None


def _unresolved_quad(ox: Any, s: Any, item: Any, store_name: str) -> Any:
    nn = ox.NamedNode
    tgt = getattr(item, "target_export_id", None) or getattr(item, "target", None)
    if getattr(item, "field", None) and tgt:
        return ox.Quad(s, nn(field_iri(item.field)), nn(unresolved_iri(tgt, store_name)), s)
    return None


def edge_quads(ox: Any, s: Any, export_id: str, out_edges: Any, unresolved: Any, store_name: str) -> list[Any]:
    """Quads de las aristas salientes de un documento y de sus referencias sin resolver."""
    quads: list[Any] = []
    for edge in out_edges:
        quad = _edge_quad(ox, s, export_id, edge, store_name)
        if quad is not None:
            quads.append(quad)
    for item in unresolved:
        quad = _unresolved_quad(ox, s, item, store_name)
        if quad is not None:
            quads.append(quad)
    return quads


def _section_literal_quads(ox: Any, sec_node: Any, sec: Any, s: Any) -> list[Any]:
    nn = ox.NamedNode
    quads = [ox.Quad(sec_node, nn(RDF_TYPE), nn(vocab_iri("Section")), s)]
    for sem_key, term in (("heading", "sectionHeading"), ("hash", "sectionHash")):
        if sec.semantics.get(sem_key):
            quads.append(ox.Quad(sec_node, nn(vocab_iri(term)), ox.Literal(str(sec.semantics[sem_key])), s))
    if sec.semantics.get("ord") is not None:
        quads.append(ox.Quad(sec_node, nn(vocab_iri("sectionOrd")), to_literal(ox, int(sec.semantics["ord"])), s))
    return quads


def section_quads(ox: Any, s: Any, export_id: str, sec: Any, store_name: str) -> list[Any]:
    """Quads de una sección: tipo, literales y tags semánticos."""
    nn = ox.NamedNode
    sec_node = nn(section_iri(export_id, sec.semantics.get("path") or "", store_name))
    quads = _section_literal_quads(ox, sec_node, sec, s)
    for tag in sec.semantics.get("semantic_tags") or ():
        quads.append(ox.Quad(sec_node, nn(vocab_iri("taggedAs")), nn(tag_iri(tag)), s))
    return quads
