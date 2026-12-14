"""The common envelope of the primitive catalog (`docs/architecture/primitive-catalog.md` §1).

Every primitive receives one JSON object and answers the envelope: success carries
`{ok, command, store, revision, data, warnings}`; failure carries
`{ok, error: {type, message, data}, exit}` with the exit classes of §1
(0 ok, 1 missing, 2 ambiguous, 3 rejected, 4 conflict, 5 store, 6 usage, 7 capacity,
70 unexpected). This module names no consumer and knows no store operation: it only
shapes answers, maps sldb's own exceptions onto those classes and reads doc refs.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any
import sldb.api as api
import sldb.core.exceptions as core_exceptions

_RULE_VIOLATION = getattr(core_exceptions, "SLDBRuleViolationError", ())
_DOCUMENT_TARGET = getattr(core_exceptions, "SLDBDocumentTargetError", ())

EXIT_MISSING, EXIT_AMBIGUOUS, EXIT_REJECTED = 1, 2, 3
EXIT_CONFLICT, EXIT_STORE, EXIT_USAGE, EXIT_UNEXPECTED = 4, 5, 6, 70


class PrimitiveFailure(Exception):
    """A refusal of one primitive, already classified for the envelope."""

    def __init__(self, error_type: str, exit_code: int, message: str, data: dict[str, Any] | None = None) -> None:
        super().__init__(message)
        self.error_type, self.exit_code, self.message = error_type, exit_code, message
        self.data = data or {}


def fail(error_type: str, exit_code: int, message: str, data: dict[str, Any] | None = None) -> PrimitiveFailure:
    """The failure one primitive raises to answer its envelope."""
    return PrimitiveFailure(error_type, exit_code, message, data)


def usage(message: str, data: dict[str, Any] | None = None) -> PrimitiveFailure:
    """A malformed request (exit 6): missing or ill-typed fields of the one JSON object."""
    return fail("sldb/usage", EXIT_USAGE, message, data)


def rejected(message: str, data: dict[str, Any] | None = None) -> PrimitiveFailure:
    """A well-formed request the store refuses (exit 3)."""
    return fail("sldb/rejected", EXIT_REJECTED, message, data)


def missing(message: str, data: dict[str, Any] | None = None) -> PrimitiveFailure:
    """What was asked for is not there (exit 1)."""
    return fail("sldb/missing", EXIT_MISSING, message, data)


def conflict(message: str, data: dict[str, Any] | None = None) -> PrimitiveFailure:
    """A guard did not hold, or a confirmation is missing (exit 4); nothing was written."""
    return fail("sldb/conflict", EXIT_CONFLICT, message, data)


def jsonable(value: Any) -> Any:
    """A JSON-ready shape of an api result: pydantic models dumped, paths as strings."""
    if hasattr(value, "model_dump"):
        return value.model_dump(mode="json")
    if isinstance(value, Path):
        return str(value)
    if isinstance(value, dict):
        return {str(k): jsonable(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [jsonable(v) for v in value]
    return value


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


def failure_for(error: Exception) -> tuple[str, str, int, dict[str, Any]]:
    """`(type, message, exit, data)` for an exception a primitive let escape."""
    if isinstance(error, PrimitiveFailure):
        return error.error_type, error.message, error.exit_code, error.data
    findings = [f.as_dict() for f in getattr(error, "findings", []) if hasattr(f, "as_dict")]
    rejections = jsonable(getattr(error, "rejections", []))
    if isinstance(error, api.EdgeRejection):
        return "sldb/rejected", str(error), EXIT_REJECTED, {"rejections": rejections}
    if isinstance(error, api.ConflictError):
        return "sldb/conflict", str(error), EXIT_CONFLICT, {"ref": error.ref, "expected": error.expected, "actual": error.actual}
    if isinstance(error, api.AmbiguousSelectionError):
        return "sldb/ambiguous", str(error), EXIT_AMBIGUOUS, {"candidates": error.candidates}
    if isinstance(error, PermissionError):
        return "sldb/level", str(error), EXIT_USAGE, {}
    if "Unavailable" in type(error).__name__:
        return "sldb/capacity", str(error), 7, {}
    if isinstance(error, FileNotFoundError):
        return "sldb/missing", str(error), EXIT_MISSING, {}
    if _RULE_VIOLATION and isinstance(error, _RULE_VIOLATION):
        return "sldb/rejected", str(error), EXIT_REJECTED, {"findings": findings}
    if isinstance(error, api.SLDBStoreError):
        return "sldb/store", str(error), EXIT_STORE, {}
    if _DOCUMENT_TARGET and isinstance(error, _DOCUMENT_TARGET):
        return "sldb/missing", str(error), EXIT_MISSING, {}
    if isinstance(error, (api.SLDBValidationError, ValueError, KeyError, TypeError)):
        return "sldb/rejected", str(error), EXIT_REJECTED, {"findings": findings} if findings else {}
    return "sldb/unexpected", str(error), EXIT_UNEXPECTED, {}


def require(request: dict[str, Any], *fields: str) -> None:
    """Every named field present (and not None) in the one JSON object."""
    absent = [f for f in fields if request.get(f) is None]
    if absent:
        raise usage(f"the request is missing {', '.join(absent)}", {"missing": absent})


def doc_ref(request: dict[str, Any]) -> tuple[str, str]:
    """`(model, name)` from `doc` (`Model:name` or `Model/name`) or from separate `model`/`name` fields."""
    raw = request.get("doc") or request.get("document")
    if raw:
        text = str(raw)
        for sep in (":", "/"):
            if sep in text:
                model, _, name = text.partition(sep)
                if model and name:
                    return model, name
        raise usage(f"a document reference is `Model:name`, not {raw!r}", {"doc": raw})
    model, name = request.get("model"), request.get("name")
    if model and name:
        return str(model), str(name)
    raise usage("name the document with `doc` (`Model:name`) or with `model` and `name`", {})


def slash(doc: tuple[str, str]) -> str:
    """The `Model/name` form the document api functions take."""
    return f"{doc[0]}/{doc[1]}"


def export_id(doc: tuple[str, str]) -> str:
    """The `Model:name` form the edge index and this catalog take."""
    return f"{doc[0]}:{doc[1]}"
