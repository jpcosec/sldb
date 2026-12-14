"""One document's whole contribution to the edge index, ready to be its shard."""

from __future__ import annotations

from functools import cache, partial
from typing import Any, Callable

from sldb.store.edge_index.composition_edges import composition_edges
from sldb.store.edge_index.declared_references import declared_reference_edges
from sldb.store.edge_index.doc_anchor_edges import doc_anchor_edges
from sldb.store.edge_index.doc_kinds import special_contribution
from sldb.store.edge_index.node_ids import doc_node_id
from sldb.store.edge_index.doc_structure import document_structure
from sldb.store.edge_index.payload_projection import read_payload, with_projection
from sldb.store.edge_index.records import tag_nodes
from sldb.store.edge_index.text_link_edges import text_link_edges
from sldb.store.models import DocEdges, DocumentEntry, SectionContextRecord


def build_doc_edges(model_name: str, doc: DocumentEntry, sections: list[SectionContextRecord], payload_of: Callable[[], dict[str, Any] | None], model_type: Any | None = None, text_of: Callable[[], str | None] | None = None) -> DocEdges:
    """A relation type, relation or anchor document contributes what it declares; any other
    document contributes itself, its sections, and the references its model declares. Either
    way its tags become nodes: a tag exists in the index because some document, model or DAG
    entry carries it.

    Args:
        model_name: Model the document is tracked under.
        doc: The document's index entry (name, path, hashes, tags).
        sections: The document's sections, from its sections shard.
        payload_of: Reads the document's field payload, at most once: for the special kinds,
            for the declared references, and for the document node's projection. A payload
            that does not extract (its model rejects the text) reads as None for all three, so
            one invalid document does not stop the rebuild of the rest (inbox 3895e9f7, H2).
        model_type: The imported model class, or None when it cannot be imported; without it
            no declared reference is read, as in `build_model_edges`.
        text_of: Reads the document's raw text for its text links; None (the default, for
            callers that do not read it) contributes no text edges.

    Returns:
        The shard, not yet stamped with `source_hash` / `edges_version` (the caller's cache keys).
        Its document node carries the projection (`payload_projection`).
    """
    payload_of = cache(partial(read_payload, payload_of, doc))  # one the model rejects reads as None (inbox 3895e9f7 H2)
    special = special_contribution(model_name, doc, payload_of)
    part = special or document_structure(model_name, doc, sections)
    edges = part.edges + _declared_edges(model_name, doc, model_type, payload_of, special is not None)
    edges += _text_edges(model_name, doc, special is not None, text_of)
    tags = set(doc.semantic_tags).union(*(s.semantic_tags for s in sections))
    nodes = with_projection(part.nodes, doc_node_id(f"{model_name}:{doc.name}"), doc, model_type, payload_of)
    return DocEdges(doc_name=doc.name, model_name=model_name, semantic_tags=sorted(set(doc.semantic_tags)), nodes=nodes + tag_nodes(tags), edges=edges)


def _text_edges(model_name: str, doc: DocumentEntry, is_special: bool, text_of: Callable[[], str | None] | None) -> list:
    """The links written in the body, read off the text itself (not the payload): they belong
    to every plain document whatever its model declares, and to no special one (2026-12-14
    decision, point 4). An unreadable text contributes none, as an unextractable payload does."""
    if is_special or text_of is None:
        return []
    try:
        text = text_of()
    except (OSError, ValueError):
        return []
    return text_link_edges(doc_node_id(f"{model_name}:{doc.name}"), text) if text else []


def _declared_edges(model_name: str, doc: DocumentEntry, model_type: Any | None, payload_of: Callable[[], dict[str, Any] | None], is_special: bool):
    """The model's declared references, read only when it declares any: the payload is a file
    read per document, and most models declare none.

    A relation, relation type or anchor document is skipped: its id fields are the edge it
    already contributes (`RelationDoc.__references__` names the ends of that very edge), so
    reading them again would assert a second, untyped edge beside it.
    """
    if is_special or model_type is None:
        return []
    if not _declares_links(model_type):
        return []
    payload, source = payload_of(), doc_node_id(f"{model_name}:{doc.name}")
    references = declared_reference_edges(model_name, doc.name, model_type, payload)
    return references + doc_anchor_edges(source, model_type, payload) + composition_edges(source, model_type, payload)


def _declares_links(model_type: Any) -> bool:
    """Whether the model names other documents at all: otherwise its payload is not read."""
    dunders = ("__references__", "__containment__", "__compositions__", "__doc_anchors__")
    return any(getattr(model_type, name, None) for name in dunders)
