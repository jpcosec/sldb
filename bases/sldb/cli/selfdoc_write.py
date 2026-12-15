"""Persist prepared documentation through SLDB document tracking operations."""
from __future__ import annotations

from pathlib import Path
from sldb.stores.schema.model_registry.add_model import add_model
from sldb.cli.selfdoc_write_batch import write_changed
from sldb.selfdoc.planned_document import PlannedDocument
from sldb.store.io import load_store_index
from sldb.store.source_read import read_source_text


def write_documents(plans: list[PlannedDocument], store: Path, root: Path) -> int:
    """Register models and apply only changed or untracked records.

    The batch costs what its documents cost: each write defers the model summary, the derived
    indexes, the declaration sync and the `on_write` rules (one rule graph for the batch,
    not one per document), and they run once here (`flush_batch` in
    `selfdoc_write_batch`), so writing the Nth document does not redo the first N-1 (a
    from-scratch sync of thousands of symbols was quadratic). They also run when a write
    fails part-way, leaving the store as far as the documents already written describe it,
    as the per-document rebuilds used to.
    """
    _check_before_images(plans)
    _register_models(plans, store, root)
    return write_changed(plans, store, root)


def _check_before_images(plans: list[PlannedDocument]) -> None:
    for plan in plans:
        current = read_source_text(plan.path) if plan.path.exists() else None  # resolved by the plan, after its symlink check
        if current != plan.previous:
            raise ValueError(f"Document changed during planning: {plan.path}")


def _register_models(plans, store, root):
    existing = {entry.name for entry in load_store_index(store).models}
    for name in sorted({plan.model_name for plan in plans} - existing):
        add_model(store, f"sldb.models.knowledge_surface:{name}", str(root))
