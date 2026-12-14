"""Writing a prepared documentation batch (`selfdoc_write`): one registry for the
batch, each write deferring the derived rebuilds and the declaration, flushed once."""
from __future__ import annotations

from pathlib import Path

from sldb.api.documents.payload_save import save_document_payload
from sldb.api.documents.track_document_file import track_document_file
from sldb.api.model_registry.model_reference import resolve_model_ref
from sldb.api.stores.declaration_sync import declare_tracked_many, project_relative
from sldb.store.io.utils import StoreIOUtils
from sldb.store.ops import flush_deferred_indexes
from .selfdoc_registry import DocumentationRegistry


def write_changed(plans, store, root) -> int:
    # One registry for the batch: its indexes are loaded once. A document written here is not
    # written again (plans name distinct documents), so the cached maps stay sufficient for
    # the plans still to come; recreating the registry per document reloaded the whole
    # documents index (and re-resolved every path in it) per write.
    registry = DocumentationRegistry(store, root)
    state = {"written": 0, "declared": [], "models": {}}
    try:
        _write_plans(plans, registry, state, store, root)
    finally:
        if state["written"]:
            flush_batch(store, root, state["models"], state["declared"])
    return state["written"]


def _write_plans(plans, registry, state, store, root) -> None:
    for plan in plans:
        _write_one(plan, registry, state, store, root)


def _write_one(plan, registry, state, store, root) -> None:
    status = registry.status(plan)
    if not (plan.changed or status):
        return
    save_document(plan, status, store, root)
    state["written"] += 1
    _note_model(state, registry, plan)
    _note_declared(state, plan, root, status)


def _note_model(state, registry, plan) -> None:
    if (entry := registry.models.get(plan.model_name)) is not None:
        state["models"][plan.model_name] = (entry, type(plan.payload))


def _note_declared(state, plan, root, status) -> None:
    if status == "untracked":
        state["declared"].append((plan.model_name, project_relative(root, plan.path), plan.payload.id))


def flush_batch(store, root, models, declared) -> None:
    """The model summaries, derived indexes and declaration entries the batch deferred, once."""
    flush_deferred_indexes(store, root, models.values(), resolve_model_ref, str(root))
    declare_tracked_many(store, root, declared)


def save_document(plan, status, store, root):
    if status != "untracked":
        save_document_payload(store, plan.model_name, plan.payload.id, plan.payload.model_dump(mode="json"), str(root), defer_derived=True)
        return
    if plan.changed:
        StoreIOUtils._atomic_write(plan.path, plan.markdown)
    track_document_file(store, plan.model_name, plan.path, plan.payload.id, str(root), defer_derived=True, defer_declaration=True)
