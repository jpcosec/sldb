"""Prevalidation of each batch change for the HTTP contract: shape, ids, stale `expected`,
target path. The model checks (round-trip, guards by source hash, free targets) are
`sldb.api.apply_batch`'s own prevalidation; `save_routes` maps its errors to 409/422."""

from __future__ import annotations

import re
from collections import Counter
from pathlib import Path
from typing import Any

from sldb.stores.schema.model_registry.load_registered_model import load_registered_model
from sldb.cli.serve.save_create_path import create_path, default_document_path
from sldb.cli.serve.save_errors import bad, payload_error, pointed, track_error, tracked_error
from sldb.core.exceptions import SLDBError

ID_PATTERN = re.compile(r"^[a-zA-Z0-9][a-zA-Z0-9_-]{0,159}$")
_TRACKED_ACTIONS = ("update", "delete", "move", "untrack")

__all__ = ["ID_PATTERN", "bad", "create_path", "create_target", "default_document_path", "prevalidate"]


def prevalidate(change: dict[str, Any], name: str, current: dict[str, Any], docs: list[Any], store_path: Path, project_root: Path, pythonpath: str, batch_creates: Counter[str] | None = None) -> tuple[Path | None, tuple[dict[str, Any], int] | None]:
    action = change.get("action")
    existing = current.get(name)
    if action == "create":
        return create_target(change, name, existing, docs, store_path, project_root, pythonpath, batch_creates)
    if action == "track":
        return None, track_error(change, name, existing, project_root)
    if action in _TRACKED_ACTIONS:
        return None, tracked_error(change, name, action, existing)
    return None, bad("Operación inválida.")


def create_target(change: dict[str, Any], name: str, existing: Any, docs: list[Any], store_path: Path, project_root: Path, pythonpath: str, batch_creates: Counter[str] | None = None) -> tuple[Path | None, tuple[dict[str, Any], int] | None]:
    model_name, error = _create_name_check(change, name, existing)
    if error is not None:
        return None, error
    registered, error = _load_registered(store_path, model_name, pythonpath)
    if error is not None:
        return None, error
    canonical = registered.entry.name
    if (error := _singleton_error(registered, canonical, docs, batch_creates)) is not None:
        return None, error
    return _create_at(change, name, registered, canonical, docs, project_root, batch_creates)


def _create_at(change: dict[str, Any], name: str, registered: Any, canonical: str, docs: list[Any], project_root: Path, batch_creates: Counter[str] | None) -> tuple[Path | None, tuple[dict[str, Any], int] | None]:
    target, error = create_path(change, name, registered.model_type, canonical, docs, project_root)
    if error is not None:
        return None, error
    result, error = pointed(target, name)
    if error is None and batch_creates is not None:
        batch_creates[canonical] += 1
    return result, error


def _create_name_check(change: dict[str, Any], name: str, existing: Any) -> tuple[str | None, tuple[dict[str, Any], int] | None]:
    """A create's name must be new and a valid id, its payload a dict, its model named."""
    if existing is not None:
        return None, bad(f"Ya existe el documento {name}.", 409)
    if not ID_PATTERN.fullmatch(name):
        return None, bad("El ID nuevo solo admite letras, números, guiones y guiones bajos.")
    if (error := payload_error(change, name)) is not None:
        return None, error
    model_name = change.get("model")
    if not isinstance(model_name, str):
        return None, bad(f"Modelo inválido: {name}.")
    return model_name, None


def _load_registered(store_path: Path, model_name: str, pythonpath: str):
    try:
        return load_registered_model(store_path, model_name, pythonpath), None
    except SLDBError as exc:
        return None, bad(str(exc), 404)


def _singleton_error(registered: Any, canonical: str, docs: list[Any], batch_creates: Counter[str] | None) -> tuple[dict[str, Any], int] | None:
    if getattr(registered.model_type, "__cardinality__", "many") != "one":
        return None
    taken = sum(1 for doc in docs if doc.model_name == canonical) + (batch_creates[canonical] if batch_creates else 0)
    if taken:
        return bad(f"El modelo {canonical} admite un solo documento (__cardinality__ = 'one').", 409)
    return None



