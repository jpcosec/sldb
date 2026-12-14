"""Persist prepared documentation through SLDB document tracking operations."""
from __future__ import annotations

from pathlib import Path
from sldb.api.documents.payload_save import save_document_payload
from sldb.api.documents.track_document_file import track_document_file
from sldb.api.model_registry.add_model import add_model
from sldb.api.model_registry.model_reference import resolve_model_ref
from sldb.api.stores.declaration_sync import declare_tracked_many, project_relative
from sldb.selfdoc.planned_document import PlannedDocument
from sldb.store.io import load_store_index
from sldb.store.io.utils import StoreIOUtils
from sldb.store.ops import flush_deferred_indexes
from sldb.store.source_read import read_source_text
from .selfdoc_registry import DocumentationRegistry


def write_documents(plans: list[PlannedDocument], store: Path, root: Path) -> int:
    """Register models and apply only changed or untracked records.

    The batch costs what its documents cost: each write defers the model summary, the derived
    indexes and the declaration sync, and they run once here (`_flush_batch`), so writing the
    Nth document does not redo the first N-1 (a from-scratch sync of thousands of symbols
    was quadratic). They also run when a write fails part-way, leaving the store as far as
    the documents already written describe it, as the per-document rebuilds used to.
    """
    _check_before_images(plans)
    _register_models(plans, store, root)
    return _write_changed(plans, store, root)


def _write_changed(plans, store, root) -> int:
    # One registry for the batch: its indexes are loaded once. A document written here is not
    # written again (plans name distinct documents), so the cached maps stay sufficient for the
    # plans still to come; recreating the registry per document reloaded the whole documents
    # index (and re-resolved every path in it) per write.
    registry = DocumentationRegistry(store, root)
    written = 0
    declared: list[tuple[str, str | None, str]] = []
    models: dict[str, tuple] = {}
    try:
        for plan in plans:
            status = registry.status(plan)
            if plan.changed or status:
                _save_document(plan, status, store, root)
                written += 1
                if (entry := registry.models.get(plan.model_name)) is not None:
                    models[plan.model_name] = (entry, type(plan.payload))
                if status == "untracked":
                    declared.append((plan.model_name, project_relative(root, plan.path), plan.payload.id))
    finally:
        if written:
            _flush_batch(store, root, models, declared)
    return written


def _flush_batch(store, root, models, declared) -> None:
    """The model summaries, derived indexes and declaration entries the batch deferred, once."""
    flush_deferred_indexes(store, root, models.values(), resolve_model_ref, str(root))
    declare_tracked_many(store, root, declared)


def _check_before_images(plans: list[PlannedDocument]) -> None:
    for plan in plans:
        current = read_source_text(plan.path) if plan.path.exists() else None  # resolved by the plan, after its symlink check
        if current != plan.previous:
            raise ValueError(f"Document changed during planning: {plan.path}")


def _register_models(plans, store, root):
    existing = {entry.name for entry in load_store_index(store).models}
    for name in sorted({plan.model_name for plan in plans} - existing):
        add_model(store, f"sldb.models.knowledge_surface:{name}", str(root))


def _save_document(plan, status, store, root):
    if status != "untracked":
        save_document_payload(store, plan.model_name, plan.payload.id, plan.payload.model_dump(mode="json"), str(root), defer_derived=True)
        return
    if plan.changed:
        StoreIOUtils._atomic_write(plan.path, plan.markdown)
    track_document_file(store, plan.model_name, plan.path, plan.payload.id, str(root), defer_derived=True, defer_declaration=True)
