"""Quads de un documento: encabezado, payload y (desde `rdf_doc_edges`) aristas y secciones."""

from __future__ import annotations

from typing import Any

from sldb.store.graph.backend.lazy_oxigraph import pyoxigraph
from sldb.store.graph.backend.rdf_doc_edges import edge_quads, section_quads
from sldb.store.graph.backend.rdf_iris import DEFAULT_STORE, RDF_TYPE, doc_iri, field_iri, model_iri, split_export_id, vocab_iri
from sldb.store.graph.backend.rdf_literals import flatten_payload, reference_fields, to_literal


def _doc_name_model(record: Any, export_id: str, store_name: str) -> tuple[str, str]:
    _, parsed_model, parsed_name = split_export_id(export_id, store_name)
    model = record.node_type if record is not None else parsed_model
    name = (record.semantics.get("name") if record is not None else None) or parsed_name
    return str(name), model


def _header_quads(ox: Any, s: Any, export_id: str, record: Any, store_name: str) -> list[Any]:
    nn = ox.NamedNode
    name, model = _doc_name_model(record, export_id, store_name)
    quads = [ox.Quad(s, nn(vocab_iri("docName")), ox.Literal(name), s)]
    if model:
        quads.append(ox.Quad(s, nn(RDF_TYPE), nn(model_iri(model)), s))
    if record is not None and record.semantics.get("path"):
        quads.append(ox.Quad(s, nn(vocab_iri("docPath")), ox.Literal(str(record.semantics["path"])), s))
    if record is not None and record.source_hash:
        quads.append(ox.Quad(s, nn(vocab_iri("sourceHash")), ox.Literal(record.source_hash), s))
    return quads


def _value_quads(ox: Any, s: Any, pred: Any, item: Any) -> list[Any]:
    if item is None or isinstance(item, (dict, list)):
        return []
    return [ox.Quad(s, pred, to_literal(ox, item), s)]


def _field_quads(ox: Any, s: Any, key: str, value: Any, ref_fields: set[str]) -> list[Any]:
    quads: list[Any] = []
    if value != "":
        quads.append(ox.Quad(s, ox.NamedNode(vocab_iri("hasField")), ox.Literal(key), s))
    if key in ref_fields:
        return quads
    for item in value if isinstance(value, list) else [value]:
        quads.extend(_value_quads(ox, s, ox.NamedNode(field_iri(key)), item))
    return quads


def _payload_quads(ox: Any, s: Any, payload: dict[str, Any], ref_fields: set[str]) -> list[Any]:
    quads: list[Any] = []
    for key, value in flatten_payload(payload):
        quads.extend(_field_quads(ox, s, key, value, ref_fields))
    return quads


def document_quads(export_id: str, node_record: Any, payload: dict[str, Any] | None, out_edges: list[Any], *, sections: list[Any] = (), unresolved: list[Any] = (), store_name: str = DEFAULT_STORE) -> list[Any]:
    """Todos los quads RDF de un documento, en su propio grafo nombrado."""
    ox = pyoxigraph()
    s = ox.NamedNode(doc_iri(export_id, store_name))
    quads = _header_quads(ox, s, export_id, node_record, store_name)
    data = payload if payload is not None else (node_record.payload if node_record is not None else {})
    quads.extend(_payload_quads(ox, s, data or {}, reference_fields(out_edges, unresolved)))
    quads.extend(edge_quads(ox, s, export_id, out_edges, unresolved, store_name))
    for sec in sections:
        quads.extend(section_quads(ox, s, export_id, sec, store_name))
    return quads
