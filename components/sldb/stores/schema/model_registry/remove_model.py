"""Unregister a model (the inverse of `add_model`), with its documents only when asked."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sldb.stores.schema.model_registry.model_files import drop_model_files, forget_store_caches
from sldb.stores.schema.model_registry.model_reference import resolve_model_ref
from sldb.stores.schema.model_registry.model_registration import ModelRegistration
from sldb.stores.open_store import open_store
from sldb.stores.store_declaration import declaration_path
from sldb.stores.undeclare_model import undeclare_model
from sldb.core.exceptions import SLDBModelError
from sldb.store import documents_hash
from sldb.store.derived_rebuild import rebuild_derived_indexes
from sldb.store.io import load_models_index, load_store_index, save_store_index, store_lock
from sldb.store.io.rollback import rollback_on_error
from sldb.store.layout import store_index_path
from sldb.store.ops import cascade_store_hash


def remove_model(store: str | Path | None, model_name: str, pythonpath: str | None = None, actor: str | None = None, untrack_documents: bool = False, keep_declared: bool = False) -> ModelRegistration:
    """Unregister a model: its entry, indexes and shards go; its class is never imported.

    Args:
        store: The store (path, alias, or None to discover it).
        model_name: The registered model's name.
        pythonpath: Directory to import the remaining models from (derived indexes are rebuilt).
        actor: Optional caller label; accepted for compatibility, no longer recorded (the journal was retired on 2026-11-04).
        untrack_documents: Also stop tracking its documents (their Markdown files stay), the
            way to drop a model whose class was deleted while documents were tracked.
        keep_declared: Leave the model's entry in `.sldb/store.yaml` as it was; by default the
            entry goes too, so a clean clone does not rebuild the removed model.

    Returns:
        The registry record that was removed.

    Raises:
        SLDBModelError: The model is not registered, or still tracks documents and
            `untrack_documents` is False.
    """
    location = open_store(store)
    sp, root = location.store_path, location.project_root
    idx = load_store_index(sp)
    declared = _declared_only(sp, idx, model_name)
    if declared is not None:
        return declared
    entry = _removable(sp, idx, model_name, untrack_documents)
    _unregister(sp, root, idx, entry, pythonpath, keep_declared)
    return ModelRegistration(name=entry.name, model_ref=entry.model_ref, path=entry.path, version=entry.version)


def _declared_only(sp: Path, idx: Any, model_name: str) -> ModelRegistration | None:
    """The removal of a model the declaration names but the registry does not (a rebuild
    skipped it, `build/model-missing`); None when it is registered or not declared either."""
    if any(m.name == model_name for m in idx.models):
        return None
    return _undeclare(sp, model_name)


def _undeclare(sp: Path, model_name: str) -> ModelRegistration | None:
    """Drop a model that only the declaration names (its class no longer imports, so a
    rebuild left it unregistered) from `.sldb/store.yaml`, with its include rules."""
    from sldb.stores.store_declaration import declaration_path, load_declaration, save_declaration

    if not declaration_path(sp).is_file():
        return None
    with store_lock(sp):
        declaration = load_declaration(sp)
        declared = next((m for m in declaration.models if m.get("name") == model_name), None)
        if declared is not None:
            save_declaration(sp, _without_model(declaration, model_name))
    return None if declared is None else ModelRegistration(name=model_name, model_ref=declared["model_ref"], path=declared.get("path", ""), version=1)


def _without_model(declaration: Any, model_name: str) -> Any:
    """The declaration without the model's entry and its include rules."""
    declaration.models = [m for m in declaration.models if m.get("name") != model_name]
    declaration.include = [rule for rule in declaration.include if rule.get("model") != model_name]
    return declaration


def _unregister(sp: Path, root: Path, idx, entry, pythonpath: str | None, keep_declared: bool = False) -> None:
    """Registry first, files last: if a rebuild raises, the store index is put back and the
    model's files were never touched. The declaration entry goes inside the same rollback,
    after the rebuild, so a failed removal leaves `store.yaml` as it was."""
    with store_lock(sp):
        documents_index = load_models_index(root / entry.models_index).documents_index
        with rollback_on_error(_restored_paths(sp, keep_declared), lambda: forget_store_caches(sp, entry.name)):
            idx.models.remove(entry)
            save_store_index(sp, idx)  # the rebuilds below read the registry from disk
            rebuild_derived_indexes(sp, root, resolve_model_ref, pythonpath)
            cascade_store_hash(sp, root, idx)
            if not keep_declared:
                undeclare_model(sp, entry.name)
        drop_model_files(sp, root, entry.name, entry.models_index, documents_index)


def _restored_paths(sp: Path, keep_declared: bool) -> list[Path]:
    """The files a failed removal puts back: the store index, and the declaration when it goes too."""
    declared = declaration_path(sp)
    return [store_index_path(sp)] if keep_declared or not declared.is_file() else [store_index_path(sp), declared]


def _removable(sp: Path, idx, model_name: str, untrack_documents: bool):
    entry = next((m for m in idx.models if m.name == model_name), None)
    if entry is None:
        raise SLDBModelError(f"Model '{model_name}' is not registered.")
    count = documents_hash.count_of(sp, model_name)
    if count and not untrack_documents:
        raise SLDBModelError(f"Model '{model_name}' still tracks {count} document(s); untrack them first, or remove them with it (`sldb models remove --with-documents`).")
    return entry
