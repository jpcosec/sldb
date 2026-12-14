"""The common envelope of the primitive catalog (`docs/architecture/primitive-catalog.md` §1).

Every primitive receives one JSON object and answers the envelope: success carries
`{ok, command, store, revision, data, warnings}`; failure carries
`{ok, error: {type, message, data}, exit}` with the exit classes of §1
(0 ok, 1 missing, 2 ambiguous, 3 rejected, 4 conflict, 5 store, 6 usage, 7 capacity,
70 unexpected). The refusal type and its factories live in `failure`, the mapping of
escaped exceptions in `failure_mapping`, and document references in `doc_refs`; this
module shapes the answers and re-exports them, so importers keep one door.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any
import sldb.api as api

from .doc_refs import doc_ref, export_id, require, slash
from .failure import EXIT_AMBIGUOUS, EXIT_CONFLICT, EXIT_MISSING, EXIT_REJECTED, EXIT_STORE, EXIT_UNEXPECTED, EXIT_USAGE, PrimitiveFailure, conflict, fail, jsonable, missing, rejected, usage
from .failure_mapping import failure_for

__all__ = ["EXIT_AMBIGUOUS", "EXIT_CONFLICT", "EXIT_MISSING", "EXIT_REJECTED", "EXIT_STORE", "EXIT_UNEXPECTED", "EXIT_USAGE", "PrimitiveFailure", "conflict", "doc_ref", "export_id", "fail", "fail_envelope", "failure_for", "jsonable", "missing", "ok_envelope", "rejected", "require", "revision_of", "scope", "slash", "usage"]


def scope(scanned: int, complete: bool = True, truncated: bool = False, stale: list[Any] | None = None) -> dict[str, Any]:
    """How far a read looked (§1, principle 8): `complete` false means "not looked", never a silent empty."""
    return {"complete": complete, "scanned": scanned, "truncated": truncated, "stale": stale or []}


def revision_of(store_path: Path) -> str | None:
    """The store fingerprint as the envelope revision, or None when it cannot be read."""
    try:
        return api.store_fingerprint(store_path).store_hash
    except Exception:
        return None


def ok_envelope(store: dict[str, Any], revision: str | None, command: str, data: dict[str, Any], warnings: list[Any] | None = None) -> dict[str, Any]:
    """The success envelope of §1."""
    return {"ok": True, "command": command, "store": store, "revision": revision, "data": jsonable(data), "warnings": warnings or []}


def fail_envelope(command: str, error_type: str, message: str, exit_code: int, data: dict[str, Any] | None = None) -> dict[str, Any]:
    """The failure envelope of §1."""
    return {"ok": False, "error": {"type": error_type, "message": message, "data": {"command": command, **jsonable(data or {})}}, "exit": exit_code}
