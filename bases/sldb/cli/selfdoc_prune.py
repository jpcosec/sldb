"""`python-sync --prune-lost`: delete the symbol documents whose symbol left the source."""
from __future__ import annotations

from sldb.stores.documents.apply_batch import apply_batch

REASON = "python-sync --prune-lost: its symbol left the source"


def split_lost(plans, report, root) -> tuple[list, list]:
    """(plans to write, lost plans to delete); a lost file the store does not track stays."""
    untracked = set(report.untracked)
    lost = [p for p in plans if p.payload.lost and str(p.path.relative_to(root)) not in untracked]
    return [p for p in plans if p not in lost and not p.payload.lost], lost


def prune_plans(lost, store) -> list[str]:
    """Delete `lost` in one `apply_batch` (what `sldb docs retire` does per document, with its reason)."""
    changes = [{"id": p.payload.id, "action": "delete", "model": p.model_name, "reason": REASON} for p in lost]
    if changes:
        apply_batch(store, changes)
    return [p.payload.id for p in lost]
