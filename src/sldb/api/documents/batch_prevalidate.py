"""Prevalidation of a batch before any write (`apply_batch`): shape, model, payload round-trip (G4),
guards, and targets (`_present`: a file to track; `_free`: a path inside the project, not taken)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sldb.api.documents.batch_guards import check_guards
from sldb.api.documents.doc_hashes import doc_hashes
from sldb.api.documents.document_lookup import find_doc
from sldb.api.documents.payload_save_steps import model_class
from sldb.api.documents.transaction_paths import default_document_path, inside
from sldb.api.model_registry.load_registered_model import load_registered_model
from sldb.api.stores.store_location import StoreLocation
from sldb.core.exceptions import ConflictError, SLDBError, SLDBStoreError, SLDBValidationError
from sldb.runtime.validation import render_model_markdown, validate_model_input_roundtrip
from sldb.store.io import load_store_index
from sldb.store.io.shards import load_document_shard
from sldb.store.layout import documents_shard_path

ACTIONS = ("create", "update", "move", "delete", "track", "untrack")


def prevalidate_changes(location: StoreLocation, changes: Any, pythonpath: str | None) -> list[dict[str, Any]]:
    """Every change checked in request order; the first problem raises, with nothing written."""
    if not isinstance(changes, list):
        raise SLDBValidationError("Expected a list of changes.")
    seen: set[str] = set()
    for change in changes:
        name = change.get("id") if isinstance(change, dict) else None
        if not isinstance(name, str) or name in seen or change.get("action") not in ACTIONS:
            raise SLDBValidationError(f"Invalid change (needs a unique string id and an action in {ACTIONS}): {change!r}")
        seen.add(name)
        _check(location, change, pythonpath)
    return changes


def _check(location: StoreLocation, change: dict[str, Any], pythonpath: str | None) -> None:
    if change["action"] not in ("create", "track"):
        _refuse_ambiguous(location, change["id"])
    existing = _existing(location, change["id"])
    if change["action"] in ("create", "track"):
        _check_new(location, change, existing, pythonpath)
    else:
        _check_tracked(location, change, existing, pythonpath)


def _refuse_ambiguous(location: StoreLocation, name: str) -> None:
    """A bare name two models track is ambiguous: refuse it instead of taking the first homonym."""
    if "/" in name:
        return
    holders = [m.name for m in load_store_index(location.store_path).models if load_document_shard(documents_shard_path(location.store_path, m.name, name)) is not None]
    if len(holders) > 1:
        raise SLDBValidationError(f"{name}: tracked by {len(holders)} models ({', '.join(holders)}); name it as Model/name.")


def _existing(location: StoreLocation, name: str) -> tuple[Any, Any] | None:
    try:
        m_entry, _, doc = find_doc(location.store_path, location.project_root, load_store_index(location.store_path), name)
    except SLDBError:
        return None
    return m_entry, doc


def _check_version(location: StoreLocation, model: str, name: str, expected_version: str | None) -> None:
    """`expected_version` against the revision a read exposes (`doc_version`, the field hash)."""
    if expected_version is None:
        return
    actual = doc_hashes(location.store_path, model, name)[1]
    if actual != expected_version:
        raise ConflictError(name, expected_version, actual)


def _check_new(location: StoreLocation, change: dict[str, Any], existing: tuple | None, pythonpath: str | None) -> None:
    if existing is not None:
        raise SLDBStoreError(f"Doc '{change['id']}' already tracked.")
    if not isinstance(change.get("model"), str):
        raise SLDBValidationError(f"{change['id']}: model must be a registered model name.")
    registered = load_registered_model(location.store_path, change["model"], pythonpath)
    if change["action"] == "track":
        _present(location, change)
        return
    _free(location, change, default_document_path(location.store_path, location.project_root, registered.entry.name, change["id"]))
    check_roundtrip(registered.model_type, change, location.project_root)


def _check_tracked(location: StoreLocation, change: dict[str, Any], existing: tuple | None, pythonpath: str | None) -> None:
    if existing is None:
        raise SLDBStoreError(f"Doc '{change['id']}' not found.")
    m_entry, doc = existing
    check_guards(location, m_entry, doc, change.get("expected_source_hash"), change.get("expected"), pythonpath, change.get("expected_content_hash"))
    _check_version(location, m_entry.name, doc.name, change.get("expected_version"))
    if change.get("model") not in (None, m_entry.name):
        raise SLDBValidationError(f"{change['id']}: a document cannot change model.")
    if change["action"] == "update":
        check_roundtrip(model_class(m_entry.model_ref, pythonpath, location.project_root), change, location.project_root)
    elif change["action"] == "move":
        _free(location, change, None)


def _present(location: StoreLocation, change: dict[str, Any]) -> None:
    if not isinstance(change.get("path"), str) or not inside(location.project_root, change["path"]).is_file():
        raise SLDBStoreError(f"{change['id']}: no file to track at {change.get('path')!r}.")


def _free(location: StoreLocation, change: dict[str, Any], default: Path | None) -> None:
    if change.get("path") is None and default is None:
        raise SLDBStoreError(f"{change['id']}: a path is required.")
    target = inside(location.project_root, change["path"]) if change.get("path") is not None else default
    if target.exists():
        raise SLDBStoreError(f"{change['id']}: file {target} already exists.")


def check_roundtrip(model_type: type, change: dict[str, Any], root: Path) -> None:
    """The payload must be an object the model renders and reads back identically (G4)."""
    payload = change.get("payload")
    if not isinstance(payload, dict):
        raise SLDBValidationError(f"{change['id']}: payload must be an object.")
    try:
        valid, details = validate_model_input_roundtrip(model_type, render_model_markdown(model_type, payload, root))
    except Exception as exc:
        raise SLDBValidationError(f"{change['id']}: {exc}") from exc
    if not valid:
        raise SLDBValidationError(f"{change['id']}: payload does not round-trip under {model_type.__name__}.", details)
