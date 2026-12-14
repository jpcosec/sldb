"""Point each text link at the document it names, or report it.

A shard records a text link as written (`text_link_edges`); which document a name or a
path names depends on what else is tracked, so it is decided here, when the index is
composed, by the same rules a link in prose resolves by (`links.resolver`): a tracked
name first, then a path relative to the linking document and to the root. Unlike that
resolver, a name two models track is not silently the last one: it is `ambiguous` and
no edge is kept. A target in another store (`alias:doc`) is out of scope here -- the
text syntax does not express it -- and is reported like any other miss.
"""

from __future__ import annotations

from posixpath import dirname, join
from typing import Any

from sldb.store.edge_index.composition_targets import normalized_ref
from sldb.store.edge_index.declared_references import looks_like_path
from sldb.store.edge_index.node_ids import doc_node_id
from sldb.store.edge_index.unresolved_reference import UnresolvedReference
from sldb.store.models import EdgeRecord

_DOC = "sldb://document/"


def place_text(e: EdgeRecord, ctx: Any, kept: list[EdgeRecord], unresolved: list[UnresolvedReference]) -> None:
    """The text link, pointed at its document; or its report in `unresolved`."""
    target, reason = _resolve_text(e, ctx)
    if target is not None:
        kept.append(EdgeRecord(source=e.source, target=target, relation=e.relation, metadata=e.metadata))
    else:
        unresolved.append(_report_text(e, ctx.nodes, reason or "missing_document"))


def _resolve_text(e: EdgeRecord, ctx: Any) -> tuple[str | None, str | None]:
    """(target node id or None, why not) for the `declared` a text link carries."""
    base = e.metadata["declared"].partition("#")[0].strip()
    hits = _by_name(base, _store_of(e.source), ctx)
    if len(hits) == 1:
        return hits[0], None
    if len(hits) > 1:
        return None, "ambiguous"
    if _store_of(e.source) is None and looks_like_path(base):
        owner = _by_path(e.source, base, ctx)
        return (owner, None) if owner is not None else (None, "unknown_path")
    return None, "missing_document"


def _by_name(base: str, store: str | None, ctx: Any) -> list[str]:
    """Every `Model:base` the index tracks (qualified by the source's store when linked)."""
    prefix = f"{store}:" if store else ""
    return [i for model, _ in getattr(ctx, "models", ()) if (i := doc_node_id(f"{prefix}{model}:{base}")) in ctx.nodes]


def _by_path(source: str, base: str, ctx: Any) -> str | None:
    """The document that owns `base` as a path: relative to the source document, then to the root."""
    node = ctx.nodes.get(source)
    source_path = str(node.semantics.get("path") or "") if node is not None else ""
    candidates = [join(dirname(source_path), base), base] if source_path else [base]
    return next((o for c in candidates if (o := ctx.owners.get(normalized_ref(c))) is not None), None)


def _store_of(source: str) -> str | None:
    """The link name of a linked store's document (`sldb://document/store:Model:name`)."""
    parts = source[len(_DOC):].split("#", 1)[0].split(":")
    return parts[0] if source.startswith(_DOC) and len(parts) == 3 else None


def _report_text(e: EdgeRecord, nodes: dict, reason: str) -> UnresolvedReference:
    """A text link that named nothing: field `text`, its own relation (`references`/`composes`)."""
    source = nodes.get(e.source)
    semantics = source.semantics if source is not None else {}
    export = e.source[len(_DOC):] if e.source.startswith(_DOC) else e.source
    return UnresolvedReference(source=export, model=semantics.get("model") or export.rsplit(":", 2)[-2], field="text", target=e.metadata["declared"],
                               relation=e.relation, reason=reason, source_path=semantics.get("path"))
