"""What a document's text links contribute: one derived edge per `[[destino]]` in its body.

A link written by hand in prose (`[[destino]]`, `[predicado:: [[destino]]]`,
`![[doc]]`) is a relation like any other (decided 2026-12-14, option A in
`docs/architecture/enlaces-del-texto-como-aristas.md`): `references` for a plain or
predicated link — the predicate rides in `metadata.predicate`, it is not the relation —
and `composes` for a transclusion, distinguished from a declared composition by
`origin: "text"`.

Like a declared reference, a shard records the target as written (`declared`) behind a
pending target: which document a name or a path names depends on what else is tracked,
so it is pointed at its document when the index is composed (`declared_resolution`),
and what names nothing is reported there, never stored as an edge. Links inside code
do not count: the scan is `links.parser.parse_links`, the same one the links commands use.
"""

from __future__ import annotations

from sldb.links.parser import parse_links
from sldb.store.edge_index.declared_references import PENDING_TARGET
from sldb.store.edge_index.records import edge
from sldb.store.models import EdgeRecord


def text_link_edges(source: str, text: str) -> list[EdgeRecord]:
    """One pending `references`/`composes` edge per link in `text`, in `parse_links` order."""
    return [_link_edge(source, link) for link in parse_links(text)] if "[[" in text else []


def _link_edge(source: str, link) -> EdgeRecord:
    """The pending edge one parsed link contributes: `composes` for a transclusion."""
    relation = "composes" if link.kind == "transclusion" else "references"
    metadata = {"kind": link.kind, "declared": link.target}
    if link.predicate:
        metadata["predicate"] = link.predicate
    if (anchor := link.target.partition("#")[2].strip()):
        metadata["anchor"] = anchor
    return edge(source, PENDING_TARGET + link.target, relation, "text", **metadata)
