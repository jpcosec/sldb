"""Which stale document an edge points at (`store_changes`): an export id in its target, a field
reference's declared value (export id, path, or a bare name an allowed model carries), or its
reference path."""

from __future__ import annotations

from sldb.store.edge_index.resolve_context import normalized_ref
from sldb.store.models import EdgeRecord


DOCUMENT_PREFIX = "sldb://document/"


def stale_target_of(edge: EdgeRecord, stale: set[str], by_path: dict[str, str], bases_by_model: dict[str, list[str]]) -> str | None:
    """The stale document an edge points at, as written in its shard; None when it points elsewhere or nowhere known."""
    if edge.target.startswith(DOCUMENT_PREFIX) and ":" in edge.target[len(DOCUMENT_PREFIX):]:
        export_id = edge.target[len(DOCUMENT_PREFIX):].split("#", 1)[0]
        return export_id if export_id in stale else None
    declared = str(edge.metadata.get("declared") or "")
    if declared:
        return _declared_target(edge, declared, stale, by_path, bases_by_model)
    ref_path = str(edge.metadata.get("ref_path") or "")
    owner = by_path.get(normalized_ref(ref_path)) if ref_path else None
    return owner if owner in stale else None


def _allowed_by(model: str, allowed: list[str], bases_by_model: dict[str, list[str]]) -> bool:
    """Whether `model` is an allowed model or a submodel of one (its bases include an allowed name)."""
    return model in allowed or bool(set(allowed) & set(bases_by_model.get(model, [])))


def _declared_target(edge: EdgeRecord, declared: str, stale: set[str], by_path: dict[str, str], bases_by_model: dict[str, list[str]]) -> str | None:
    """The stale document a field reference names: its export id, its path, or a bare name that
    one stale document of an allowed model (or a subtype of one) carries."""
    if declared in stale:
        return declared
    if (owner := by_path.get(normalized_ref(declared))) in stale:
        return owner
    allowed = [str(m) for m in edge.metadata.get("allowed_models") or []]
    hits = [e for e in stale if e.rsplit(":", 1)[-1] == declared and (not allowed or _allowed_by(e.split(":", 1)[0], allowed, bases_by_model))]
    candidates = [e for e in hits if e.split(":", 1)[0] in allowed] or hits
    return candidates[0] if len(candidates) == 1 else None
