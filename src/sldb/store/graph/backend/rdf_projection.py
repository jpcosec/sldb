"""Project an `EdgeIndex` into a `pyoxigraph.Store` (one named graph per document)."""

from __future__ import annotations

from collections import defaultdict
from typing import Any

from sldb.store.edge_index.node_ids import as_node_id, bare, kind
from sldb.store.graph.backend.lazy_oxigraph import pyoxigraph
from sldb.store.graph.backend.rdf_iris import (
    DEFAULT_STORE,
    RDF_TYPE,
    RDFS_CLASS,
    RDFS_SUBCLASS_OF,
    SKOS_BROADER,
    SKOS_EXACT_MATCH,
    XSD_NS,
    doc_iri,
    field_iri,
    model_iri,
    rel_iri,
    schema_graph_iri,
    section_iri,
    split_export_id,
    tag_iri,
    unresolved_iri,
    vocab_iri,
)

_FORMATS = ("trig", "nquads", "turtle", "nt")


def to_literal(ox: Any, value: Any) -> Any:
    """Convert a Python scalar into a typed `pyoxigraph.Literal`."""
    if isinstance(value, bool):
        return ox.Literal("true" if value else "false", datatype=ox.NamedNode(f"{XSD_NS}boolean"))
    if isinstance(value, int):
        return ox.Literal(str(value), datatype=ox.NamedNode(f"{XSD_NS}integer"))
    if isinstance(value, float):
        return ox.Literal(str(value), datatype=ox.NamedNode(f"{XSD_NS}double"))
    return ox.Literal(str(value))


def _flatten_payload(payload: dict[str, Any], prefix: str = "") -> list[tuple[str, Any]]:
    """Flatten nested dicts (`a.b`) for RDF predicate projection; skip `None`."""
    items: list[tuple[str, Any]] = []
    for key, value in payload.items():
        if value is None:
            continue
        full = f"{prefix}{key}"
        if isinstance(value, dict):
            items.extend(_flatten_payload(value, f"{full}."))
        else:
            items.append((full, value))
    return items


def schema_quads(index: Any, store_name: str = DEFAULT_STORE) -> list[Any]:
    """Quads for model classes, reference field markers, and the semantic tag DAG."""
    ox = pyoxigraph()
    nn = ox.NamedNode
    g = nn(schema_graph_iri(store_name))
    quads: list[Any] = []
    for node in index.nodes.values():
        if kind(node.id) == "model":
            m = nn(model_iri(bare(node.id)))
            quads.append(ox.Quad(m, nn(RDF_TYPE), nn(RDFS_CLASS), g))
            for base in node.semantics.get("base_models") or ():
                quads.append(ox.Quad(m, nn(RDFS_SUBCLASS_OF), nn(model_iri(base)), g))
            for tag in node.semantics.get("semantic_tags") or ():
                quads.append(ox.Quad(m, nn(vocab_iri("modelTag")), nn(tag_iri(tag)), g))
    quads.extend(_schema_edge_quads(ox, index, g))
    return quads


def _schema_edge_quads(ox: Any, index: Any, g: Any) -> list[Any]:
    nn = ox.NamedNode
    quads: list[Any] = []
    ref_fields = {e.metadata.get("field") for e in index.edges if e.relation == "references" and e.metadata.get("field")}
    ref_fields |= {u.field for u in getattr(index, "unresolved_references", ()) if getattr(u, "field", None)}
    for field in sorted(ref_fields):
        quads.append(ox.Quad(nn(field_iri(field)), nn(RDF_TYPE), nn(vocab_iri("ReferenceField")), g))
    for edge in index.edges:
        if edge.relation == "semantic_parent":
            quads.append(ox.Quad(nn(tag_iri(bare(edge.source))), nn(SKOS_BROADER), nn(tag_iri(bare(edge.target))), g))
        elif edge.relation == "semantic_equivalent":
            quads.append(ox.Quad(nn(tag_iri(bare(edge.source))), nn(SKOS_EXACT_MATCH), nn(tag_iri(bare(edge.target))), g))
    return quads


def document_quads(
    export_id: str,
    node_record: Any,
    payload: dict[str, Any] | None,
    out_edges: list[Any],
    *,
    sections: list[Any] = (),
    unresolved: list[Any] = (),
    store_name: str = DEFAULT_STORE,
) -> list[Any]:
    """Build all RDF quads for one document inside its own named graph."""
    ox = pyoxigraph()
    nn = ox.NamedNode
    s = nn(doc_iri(export_id, store_name))
    quads = _doc_header_quads(ox, s, export_id, node_record, store_name)
    data = payload if payload is not None else (node_record.payload if node_record is not None else {})
    ref_fields = {e.metadata.get("field") for e in out_edges if e.relation == "references" and e.metadata.get("field")}
    ref_fields |= {u.field for u in unresolved if getattr(u, "field", None)}
    quads.extend(_payload_quads(ox, s, data or {}, ref_fields))
    quads.extend(_edge_quads(ox, s, export_id, out_edges, unresolved, store_name))
    for sec in sections:
        quads.extend(_section_quads(ox, s, export_id, sec, store_name))
    return quads


def _doc_header_quads(ox: Any, s: Any, export_id: str, record: Any, store_name: str) -> list[Any]:
    nn = ox.NamedNode
    _, parsed_model, parsed_name = split_export_id(export_id, store_name)
    model = record.node_type if record is not None else parsed_model
    name = (record.semantics.get("name") if record is not None else None) or parsed_name
    quads = [ox.Quad(s, nn(vocab_iri("docName")), ox.Literal(str(name)), s)]
    if model:
        quads.append(ox.Quad(s, nn(RDF_TYPE), nn(model_iri(model)), s))
    if record is not None and record.semantics.get("path"):
        quads.append(ox.Quad(s, nn(vocab_iri("docPath")), ox.Literal(str(record.semantics["path"])), s))
    if record is not None and record.source_hash:
        quads.append(ox.Quad(s, nn(vocab_iri("sourceHash")), ox.Literal(record.source_hash), s))
    return quads


def _payload_quads(ox: Any, s: Any, payload: dict[str, Any], ref_fields: set[str]) -> list[Any]:
    nn = ox.NamedNode
    has_field = nn(vocab_iri("hasField"))
    quads: list[Any] = []
    for key, value in _flatten_payload(payload):
        if value != "":
            quads.append(ox.Quad(s, has_field, ox.Literal(key), s))
        if key in ref_fields:
            continue
        pred = nn(field_iri(key))
        values = value if isinstance(value, list) else [value]
        for item in values:
            if item is not None and not isinstance(item, (dict, list)):
                quads.append(ox.Quad(s, pred, to_literal(ox, item), s))
    return quads


def _edge_quads(ox: Any, s: Any, export_id: str, out_edges: list[Any], unresolved: list[Any], store_name: str) -> list[Any]:
    nn = ox.NamedNode
    quads: list[Any] = []
    for edge in out_edges:
        target_kind = kind(edge.target)
        if edge.relation == "references" and edge.metadata.get("field") and target_kind == "document":
            quads.append(ox.Quad(s, nn(field_iri(edge.metadata["field"])), nn(doc_iri(bare(edge.target), store_name)), s))
        elif edge.relation == "tagged_as":
            quads.append(ox.Quad(s, nn(vocab_iri("taggedAs")), nn(tag_iri(bare(edge.target))), s))
        elif edge.relation == "has_section" and "#" in edge.target:
            sec_path = edge.target.split("#", 1)[1]
            quads.append(ox.Quad(s, nn(vocab_iri("hasSection")), nn(section_iri(export_id, sec_path, store_name)), s))
        elif target_kind == "document":
            quads.append(ox.Quad(s, nn(rel_iri(edge.relation)), nn(doc_iri(bare(edge.target), store_name)), s))
    for item in unresolved:
        if getattr(item, "field", None) and (getattr(item, "target_export_id", None) or getattr(item, "target", None)):
            tgt = item.target_export_id or item.target
            quads.append(ox.Quad(s, nn(field_iri(item.field)), nn(unresolved_iri(tgt, store_name)), s))
    return quads


def _section_quads(ox: Any, s: Any, export_id: str, sec: Any, store_name: str) -> list[Any]:
    nn = ox.NamedNode
    sec_path = sec.semantics.get("path") or ""
    sec_node = nn(section_iri(export_id, sec_path, store_name))
    quads = [ox.Quad(sec_node, nn(RDF_TYPE), nn(vocab_iri("Section")), s)]
    for sem_key, term in (("heading", "sectionHeading"), ("hash", "sectionHash")):
        if sec.semantics.get(sem_key):
            quads.append(ox.Quad(sec_node, nn(vocab_iri(term)), ox.Literal(str(sec.semantics[sem_key])), s))
    if sec.semantics.get("ord") is not None:
        quads.append(ox.Quad(sec_node, nn(vocab_iri("sectionOrd")), to_literal(ox, int(sec.semantics["ord"])), s))
    for tag in sec.semantics.get("semantic_tags") or ():
        quads.append(ox.Quad(sec_node, nn(vocab_iri("taggedAs")), nn(tag_iri(tag)), s))
    return quads


def project_index(index: Any, projection: dict[str, dict[str, Any] | None] | None = None, store_name: str = DEFAULT_STORE) -> Any:
    """Create and populate a `pyoxigraph.Store` from a composed `EdgeIndex`."""
    ox = pyoxigraph()
    store = ox.Store()
    if index is None and not projection:
        return store
    out_by_src, sec_by_doc, unres_by_src, docs = _group_index(index)
    quads = schema_quads(index, store_name) if index is not None else []
    seen: set[str] = set()
    for export_id, record in docs.items():
        seen.add(export_id)
        pay = projection.get(export_id) if projection is not None and export_id in projection else record.payload
        quads.extend(document_quads(export_id, record, pay, out_by_src[record.id], sections=sec_by_doc[export_id], unresolved=unres_by_src[record.id], store_name=store_name))
    for export_id, pay in (projection or {}).items():
        if export_id not in seen:
            quads.extend(document_quads(export_id, None, pay, out_by_src[f"sldb://document/{export_id}"], store_name=store_name))
    store.bulk_extend(quads)
    return store


def _group_index(index: Any) -> tuple[dict, dict, dict, dict]:
    out_by_src: dict[str, list[Any]] = defaultdict(list)
    sec_by_doc: dict[str, list[Any]] = defaultdict(list)
    unres_by_src: dict[str, list[Any]] = defaultdict(list)
    docs: dict[str, Any] = {}
    if index is None:
        return out_by_src, sec_by_doc, unres_by_src, docs
    for edge in index.edges:
        out_by_src[edge.source].append(edge)
    for item in getattr(index, "unresolved_references", ()):
        unres_by_src[as_node_id(item.source)].append(item)
    for node in index.nodes.values():
        k = kind(node.id)
        if k == "document":
            docs[bare(node.id)] = node
        elif k == "section" and node.semantics.get("document_id"):
            sec_by_doc[node.semantics["document_id"]].append(node)
    return out_by_src, sec_by_doc, unres_by_src, docs


def serialize_store(store: Any, fmt: str = "trig") -> str:
    """Serialize an Oxigraph store to `trig`, `nquads`, `turtle` or `nt`."""
    ox = pyoxigraph()
    fmt_map = {"trig": ox.RdfFormat.TRIG, "nquads": ox.RdfFormat.N_QUADS, "turtle": ox.RdfFormat.TURTLE, "nt": ox.RdfFormat.N_TRIPLES}
    if fmt not in fmt_map:
        raise ValueError(f"Unsupported RDF format {fmt!r}; expected one of {', '.join(_FORMATS)}")
    if fmt in ("trig", "nquads"):
        return ox.serialize(store, format=fmt_map[fmt]).decode("utf-8")
    flat = ox.Store()
    flat.bulk_extend(ox.Quad(q.subject, q.predicate, q.object, ox.DefaultGraph()) for q in store)
    return ox.serialize(flat, format=fmt_map[fmt]).decode("utf-8")
