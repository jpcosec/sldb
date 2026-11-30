"""Persist prepared documentation through SLDB document tracking operations."""
from __future__ import annotations

from pathlib import Path
from sldb.api.documents.payload_save import save_document_payload
from sldb.api.documents.track_document_file import track_document_file
from sldb.api.model_registry.add_model import add_model
from sldb.api.model_registry.model_reference import resolve_model_ref
from sldb.selfdoc.planned_document import PlannedDocument
from sldb.store.io import load_store_index
from sldb.store.io.utils import StoreIOUtils
from sldb.store.source_read import read_source_text
from sldb.store.edge_rebuild import rebuild_edges_indexes
from sldb.store.section_rebuild import rebuild_sections_indexes
from .selfdoc_registry import DocumentationRegistry


def write_documents(plans: list[PlannedDocument], store: Path, root: Path) -> int:
    """Register models and apply only changed or untracked records."""
    _check_before_images(plans)
    _register_models(plans, store, root)
    written = _write_changed(plans, store, root)
    if written:
        rebuild_sections_indexes(store, root, resolve_model_ref, str(root))
        rebuild_edges_indexes(store, root, resolve_model_ref, str(root))
    return written


def _write_changed(plans, store, root) -> int:
    registry = DocumentationRegistry(store, root)
    written = 0
    for plan in plans:
        status = registry.status(plan)
        if plan.changed or status:
            _save_document(plan, status, store, root)
            registry = DocumentationRegistry(store, root)
            written += 1
    return written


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
        save_document_payload(store, plan.model_name, plan.payload.id, plan.payload.model_dump(mode="json"), str(root))
        return
    if plan.changed:
        StoreIOUtils._atomic_write(plan.path, plan.markdown)
    track_document_file(store, plan.model_name, plan.path, plan.payload.id, str(root))
