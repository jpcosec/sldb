"""Documents of any model styled with a notation, without needing a SpecDoc."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sldb.views.notations.fragments import fragments_of
from sldb.views.notations.legend import legend
from sldb.views.notations.node_view import node_view, pick_glyph
from sldb.views.notations.notation_context import notation_context
from sldb.views.notations.ring_layout import apply_rings, resolved_layout
from sldb.views.notations.store_docs import load_docs
from sldb.views.notations.view_links import REFERENCES_RELATION, collect_links
from sldb.notations.notation import ANY_RELATION
from sldb.stores.edge_reading import load_edge_index
from sldb.store.edge_index.node_id_parts import export_of, is_document
from sldb.store.doc_export_id import export_id_of

def _plain(ref: str) -> str:
    """The `Model:name` of an edge-index document id; anything else stays as it is."""
    return export_of(ref) if is_document(ref) else ref


def _reference_edges(store_path: Path, node_refs: list[str], links: list) -> list[tuple[str, str, str]]:
    """`(source, target, field)` declared-reference edges of the edge index inside the view.

    Only read when the notation declares a link for `references` or the wildcard `*`: those
    edges are the ones a field the model declared in `__references__` contributes (they carry
    the field name)."""
    if not any(link["payload"].get("relation") in (REFERENCES_RELATION, ANY_RELATION) for link in links):
        return []

    edges = load_edge_index(store_path, include_linked=False).edges
    return _reference_triples(edges, set(node_refs))


def _reference_triples(edges, in_view: set[str]) -> list[tuple[str, str, str]]:
    """`(source, target, field)` de las aristas `references` con campo declarado y ambos extremos en la vista."""
    return [
        (_plain(e.source), _plain(e.target), str(e.metadata.get("field") or ""))
        for e in edges
        if e.relation == REFERENCES_RELATION and e.metadata.get("field")
        and _plain(e.source) in in_view and _plain(e.target) in in_view
    ]


def _nodes(docs: dict, node_refs: list[str], np_: dict, glyphs: list, spec_style: dict | None, palette: dict | None) -> list:
    """The resolved node of each document in the view."""
    markers = list(np_.get("markers") or [])
    nodes = [node_view(r, docs[r]["payload"], glyphs, markers, docs[r]["model"], spec_style, palette, list(np_.get("encodings") or [])) for r in node_refs]
    apply_rings(nodes, [docs[r]["payload"] for r in node_refs], np_.get("layout") or {})
    return nodes


def _split_gaps(docs: dict, node_refs: list[str], glyphs: list) -> tuple[list[str], list[dict[str, str]]]:
    """The refs some glyph matches, and the `{id, model}` of those no glyph matches."""
    drawn: list[str] = []
    gaps: list[dict[str, str]] = []
    for r in node_refs:
        if pick_glyph(docs[r]["payload"], glyphs, docs[r]["model"]) is None:
            gaps.append({"id": r, "model": docs[r]["model"]})
        else:
            drawn.append(r)
    return drawn, gaps


def _header(ref: str, np_: dict[str, Any]) -> dict[str, Any]:
    """What the notation says about the whole view."""
    return {
        "notation": ref,
        "palette": np_.get("palette") or "",
        "level": np_.get("level", "types"),
        "layout": resolved_layout(np_.get("layout") or {"kind": "graph"}),
    }


def _result(ref: str, np_: dict, nodes: list, links_out: list, skipped: list, glyphs: list, links: list, palette, gaps: list) -> dict:
    """The resolved view: header, nodes, links, fragments, skipped and legend."""
    return {
        **_header(ref, np_),
        "nodes": nodes,
        "links": links_out,
        "fragments": fragments_of(links_out),
        "skipped": skipped,
        "gaps": gaps,
        "legend": legend(glyphs, links, nodes, palette, np_.get("encodings")),
    }


def resolve_documents(
    store: Path | str,
    notation_ref: str,
    doc_refs: list[str],
    *,
    relation_refs: list[str] | None = None,
    spec_style: dict | None = None,
    pythonpath: str | None = None,
    docs: dict[str, dict[str, Any]] | None = None,
    strict: bool = True,
) -> dict[str, Any]:
    """Documents of any model styled with a notation: nodes, links, fragments, skipped, gaps, legend.

    A document no glyph matches is a gap (`{id, model}`) unless `strict`, which raises ViewError."""
    docs = docs if docs is not None else load_docs(Path(store), pythonpath)
    ref, np_, palette, glyphs, links = notation_context(docs, notation_ref)
    node_refs = [r for r in map(export_id_of, doc_refs) if r in docs]
    gaps: list[dict[str, str]] = []
    if not strict:
        node_refs, gaps = _split_gaps(docs, node_refs, glyphs)
    nodes = _nodes(docs, node_refs, np_, glyphs, spec_style, palette)
    reference_edges = _reference_edges(Path(store), node_refs, links) if relation_refs is None else []
    out_links, skipped = collect_links(docs, node_refs, links, relation_refs, ref, palette, reference_edges=reference_edges)
    return _result(ref, np_, nodes, out_links, skipped, glyphs, links, palette, gaps)
