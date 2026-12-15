"""Applying a prepared `/save` batch through `sldb.api.apply_batch` and mapping its errors."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from pydantic import ValidationError

from sldb.stores.documents.apply_batch import apply_batch
from sldb.cli.serve.save_errors import bad
from sldb.core.exceptions import ConflictError, SLDBStoreError, SLDBValidationError


def apply_prepared(prepared: list[tuple[dict[str, Any], Any, Path | None]], store_path: Path, pythonpath: str) -> tuple[dict[str, Any], int]:
    """The whole batch through `apply_batch`: its prevalidation errors keep their HTTP status
    (409 conflict or taken target, 422 payload); a failure while applying is a 500 that rolled
    everything back."""
    try:
        report = apply_batch(store_path, [with_target(change, path) for change, _current, path in prepared], pythonpath)
    except ConflictError as exc:
        return bad(f"{exc.ref} cambió en SLDB. Recarga para evitar sobrescribirlo.", 409)
    except (SLDBStoreError, SLDBValidationError) as exc:
        return validation_body(exc) if isinstance(exc, SLDBValidationError) else bad(str(exc), 409)
    except (Exception, SystemExit) as exc:
        return {"ok": False, "error": f"No se completó el guardado: {exc}", "rolled_back": True}, 500
    return {"ok": True, "saved": report.saved}, 200


def validation_body(exc: SLDBValidationError) -> tuple[dict[str, Any], int]:
    """422 body; when pydantic rejected the payload, `details` is its `errors()` list
    (JSON-safe: no `ctx`/`input`/`url`, which may hold non-serializable objects)."""
    body, status = bad(str(exc), 422)
    cause = exc.__cause__
    if isinstance(cause, ValidationError):
        body["details"] = cause.errors(include_url=False, include_context=False, include_input=False)
    return body, status


def with_target(change: dict[str, Any], path: Path | None) -> dict[str, Any]:
    """A create carries the path prevalidation chose for it, so /save keeps placing new files
    beside the model's existing documents."""
    return {**change, "path": str(path)} if path is not None and change["action"] == "create" else change
