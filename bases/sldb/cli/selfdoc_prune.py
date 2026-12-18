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


ORPHAN_REASON = "python-sync --prune-lost: tracked, its file gone and its symbol not in the source"


def prune_orphans(store, root, system: str, plans) -> list[str]:
    """Untrack this system's symbol documents still in the index with neither a file nor a symbol
    (an interrupted prune deleted the files and rolled the index back); `split_lost` cannot see
    them, it reads the files."""
    from sldb.store import documents_hash

    planned, prefix = {p.payload.id for p in plans}, f"python-{system}-"
    orphans = [e.name for e in documents_hash.entries_of(store, "PythonSymbolDoc")
               if e.name.startswith(prefix) and e.name not in planned and not (root / e.path).exists()]
    if orphans:
        apply_batch(store, [{"id": n, "action": "untrack", "model": "PythonSymbolDoc", "reason": ORPHAN_REASON} for n in orphans])
    return orphans
