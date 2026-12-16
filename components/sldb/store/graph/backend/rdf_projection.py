"""Proyecta un `EdgeIndex` a un `pyoxigraph.Store` (un grafo nombrado por documento)."""

from __future__ import annotations

from collections import defaultdict
from typing import Any

from sldb.store.edge_index.node_ids import as_node_id, bare, kind
from sldb.store.graph.backend.lazy_oxigraph import pyoxigraph
from sldb.store.graph.backend.rdf_documents import document_quads
from sldb.store.graph.backend.rdf_iris import DEFAULT_STORE
from sldb.store.graph.backend.rdf_schema import schema_quads
from sldb.store.edge_index.node_ids import doc_node_id

_FORMATS = ("trig", "nquads", "turtle", "nt")


def _empty_groups() -> tuple[dict, dict, dict, dict]:
    return defaultdict(list), defaultdict(list), defaultdict(list), {}


def _fill_groups(index: Any, grouped: tuple) -> None:
    out_by_src, sec_by_doc, unres_by_src, docs = grouped
    for edge in index.edges:
        out_by_src[edge.source].append(edge)
    for item in getattr(index, "unresolved_references", ()):
        unres_by_src[as_node_id(item.source)].append(item)
    for node in index.nodes.values():
        _place_node(node, docs, sec_by_doc)


def _group_index(index: Any) -> tuple[dict, dict, dict, dict]:
    """Agrupa aristas, secciones y sin resolver por documento fuente."""
    grouped = _empty_groups()
    if index is not None:
        _fill_groups(index, grouped)
    return grouped


def _place_node(node: Any, docs: dict, sec_by_doc: dict) -> None:
    if kind(node.id) == "document":
        docs[bare(node.id)] = node
    elif kind(node.id) == "section" and node.semantics.get("document_id"):
        sec_by_doc[node.semantics["document_id"]].append(node)


def _projected_quads(export_id: str, record: Any, pay: Any, grouped: tuple, store_name: str) -> list[Any]:
    out_by_src, sec_by_doc, unres_by_src, _ = grouped
    src = record.id if record is not None else doc_node_id(export_id)
    sections = sec_by_doc.get(export_id, ()) if record is not None else ()
    return document_quads(export_id, record, pay, out_by_src[src], sections=sections, unresolved=unres_by_src[src], store_name=store_name)


def project_index(index: Any, projection: dict[str, dict[str, Any] | None] | None = None, store_name: str = DEFAULT_STORE) -> Any:
    """Crea un `pyoxigraph.Store` poblado desde el `EdgeIndex` compuesto."""
    ox = pyoxigraph()
    store = ox.Store()
    if index is None and not projection:
        return store
    grouped = _group_index(index)
    quads = schema_quads(index, store_name) if index is not None else []
    seen = _extend_documents(quads, grouped, projection, store_name)
    _extend_projection_only(quads, grouped, projection, seen, store_name)
    store.bulk_extend(quads)
    return store


def _extend_projection_only(quads: list, grouped: tuple, projection: Any, seen: set[str], store_name: str) -> None:
    for export_id, pay in (projection or {}).items():
        if export_id not in seen:
            quads.extend(_projected_quads(export_id, None, pay, grouped, store_name))


def _extend_documents(quads: list, grouped: tuple, projection: Any, store_name: str) -> set[str]:
    _, _, _, docs = grouped
    seen: set[str] = set()
    for export_id, record in docs.items():
        seen.add(export_id)
        pay = projection.get(export_id) if projection is not None and export_id in projection else record.payload
        quads.extend(_projected_quads(export_id, record, pay, grouped, store_name))
    return seen


def serialize_store(store: Any, fmt: str = "trig") -> str:
    """Serializa el store (`trig`, `nquads`, `turtle`, `nt`)."""
    ox = pyoxigraph()
    fmt_map = {"trig": ox.RdfFormat.TRIG, "nquads": ox.RdfFormat.N_QUADS, "turtle": ox.RdfFormat.TURTLE, "nt": ox.RdfFormat.N_TRIPLES}
    if fmt not in fmt_map:
        raise ValueError(f"Unsupported RDF format {fmt!r}; expected one of {', '.join(_FORMATS)}")
    if fmt in ("trig", "nquads"):
        return ox.serialize(store, format=fmt_map[fmt]).decode("utf-8")
    flat = ox.Store()
    flat.bulk_extend(ox.Quad(q.subject, q.predicate, q.object, ox.DefaultGraph()) for q in store)
    return ox.serialize(flat, format=fmt_map[fmt]).decode("utf-8")
