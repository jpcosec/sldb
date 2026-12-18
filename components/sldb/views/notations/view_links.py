"""The links of a view: `contains` between nodes and the relation docs among them."""

from __future__ import annotations

from typing import Any

from sldb.views.notations.link_view import link_view
from sldb.notations.notation import ANY_RELATION
from sldb.store.doc_export_id import export_id_of


def _contained(docs: dict, node_refs: list[str]) -> list[tuple[str, str]]:
    """`(parent, child)` pairs of `contains` where both are in the view."""
    in_view = set(node_refs)
    return [(ref, c) for ref in node_refs for c in map(export_id_of, docs[ref]["payload"].get("contains") or []) if c in in_view]


def _contains_links(docs: dict, node_refs: list[str], link: dict | None, palette: dict | None, skipped: list[str]) -> list:
    """One link per contained pair; pairs are skipped if the notation has no `contains` link."""
    out: list[dict[str, Any]] = []
    for ref, child in _contained(docs, node_refs):
        if link is None:
            skipped.append(f"{ref} contains {child}")
        else:
            out.append(link_view(ref, child, link, None, None, palette))
    return out


def _relation_docs(docs: dict, in_view: set[str], wanted: set[str] | None):
    """`(ref, payload)` of the wanted RelationDocs with both endpoints in the view."""
    for ref, doc in docs.items():
        if doc["model"] != "RelationDoc" or (wanted is not None and ref not in wanted):
            continue
        rp = doc["payload"]
        if export_id_of(rp.get("source_id")) in in_view and export_id_of(rp.get("target_id")) in in_view:
            yield ref, rp


def _relation_links(docs: dict, node_refs: list[str], links: tuple, wanted: set[str] | None, notation_ref: str, palette, skipped) -> list:
    """One link per relation doc, ordered by `order` then doc; unmatched relations are skipped."""
    by_relation, wildcard = links
    out: list[dict[str, Any]] = []
    for ref, rp in _relation_docs(docs, set(node_refs), wanted):
        link = by_relation.get(rp.get("relation_type")) or wildcard
        if link is None:
            skipped.append(f"{ref}: relation '{rp.get('relation_type')}' has no link in {notation_ref}")
        else:
            out.append(link_view(export_id_of(rp.get("source_id")), export_id_of(rp.get("target_id")), link, rp, ref, palette))
    return sorted(out, key=lambda l: (l["order"], l["doc"] or ""))


REFERENCES_RELATION = "references"


def _reference_links(reference_edges: list[tuple[str, str, str]], by_relation: dict, wildcard: dict | None, palette, drawn: set[tuple[str, str, str]]) -> list:
    """One link per declared-reference edge, when the notation declares a link for `references` or the wildcard `*`.

    `reference_edges` are `(source, target, field)` plain refs from the edge index; an edge a
    RelationDoc already drew (same endpoints and relation) is not drawn twice."""
    link = by_relation.get(REFERENCES_RELATION) or wildcard
    if link is None:
        return []
    out: list[dict[str, Any]] = []
    seen: set[tuple[str, str]] = set()
    for source, target, field in reference_edges:
        _append_reference_link(out, seen, drawn, source, target, field, link, palette)
    return sorted(out, key=lambda l: (l["order"], l["doc"] or ""))


def _append_reference_link(out, seen, drawn, source, target, field, link, palette) -> None:
    """Un enlace de referencia declarada, si ese par no se dibujó ya en esta vista."""
    if (source, target) in seen or (source, target, REFERENCES_RELATION) in drawn:
        return
    seen.add((source, target))
    rp = {"relation_type": REFERENCES_RELATION, "field": field, "attributes": {"field": field}}
    out.append(link_view(source, target, link, rp, None, palette))


def collect_links(docs: dict, node_refs: list[str], links: list[dict], relation_refs, notation_ref: str, palette, reference_edges: list[tuple[str, str, str]] | None = None) -> tuple[list, list]:
    """`(links, skipped)` of the view: `contains` links first, then relation links, then declared-reference links."""
    by_relation = {l["payload"]["relation"]: l for l in links if l["payload"]["relation"] != ANY_RELATION}
    wildcard = next((l for l in links if l["payload"]["relation"] == ANY_RELATION), None)
    skipped: list[str] = []
    out = _contains_links(docs, node_refs, by_relation.get("contains"), palette, skipped)
    wanted = set(relation_refs) if relation_refs is not None else None
    relation_links = _relation_links(docs, node_refs, (by_relation, wildcard), wanted, notation_ref, palette, skipped)
    out.extend(relation_links)
    out.extend(_undeclared_reference_links(wanted, reference_edges, by_relation, wildcard, palette, relation_links))
    return out, skipped


def _undeclared_reference_links(wanted, reference_edges, by_relation, wildcard, palette, relation_links) -> list:
    """Los enlaces de referencias declaradas, salvo que la vista pidió relaciones puntuales."""
    if wanted is not None or not reference_edges:
        return []
    drawn = {(l["source"], l["target"], l["relation"]) for l in relation_links}
    return _reference_links(reference_edges, by_relation, wildcard, palette, drawn)
