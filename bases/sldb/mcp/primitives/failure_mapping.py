"""Map an escaped exception onto the envelope exit classes of the primitive catalog (§1)."""

from __future__ import annotations

from typing import Any
import sldb.api as api
import sldb.core.exceptions as core_exceptions

from .failure import EXIT_AMBIGUOUS, EXIT_CONFLICT, EXIT_MISSING, EXIT_REJECTED, EXIT_STORE, EXIT_UNEXPECTED, EXIT_USAGE, PrimitiveFailure, jsonable

_RULE_VIOLATION = getattr(core_exceptions, "SLDBRuleViolationError", ())
_DOCUMENT_TARGET = getattr(core_exceptions, "SLDBDocumentTargetError", ())


def _api_failures(error: Exception, rejections: Any) -> tuple[str, str, int, dict[str, Any]] | None:
    if isinstance(error, PrimitiveFailure):
        return error.error_type, error.message, error.exit_code, error.data
    if isinstance(error, api.EdgeRejection):
        return "sldb/rejected", str(error), EXIT_REJECTED, {"rejections": rejections}
    if isinstance(error, api.ConflictError):
        return "sldb/conflict", str(error), EXIT_CONFLICT, {"ref": error.ref, "expected": error.expected, "actual": error.actual}
    if isinstance(error, api.AmbiguousSelectionError):
        return "sldb/ambiguous", str(error), EXIT_AMBIGUOUS, {"candidates": error.candidates}
    return None


def _os_failures(error: Exception) -> tuple[str, str, int, dict[str, Any]] | None:
    if isinstance(error, PermissionError):
        return "sldb/level", str(error), EXIT_USAGE, {}
    if "Unavailable" in type(error).__name__:
        return "sldb/capacity", str(error), 7, {}
    if isinstance(error, FileNotFoundError):
        return "sldb/missing", str(error), EXIT_MISSING, {}
    return None


def _store_failures(error: Exception, findings: list[Any]) -> tuple[str, str, int, dict[str, Any]] | None:
    if _RULE_VIOLATION and isinstance(error, _RULE_VIOLATION):
        return "sldb/rejected", str(error), EXIT_REJECTED, {"findings": findings}
    if isinstance(error, api.SLDBStoreError):
        return "sldb/store", str(error), EXIT_STORE, {}
    if _DOCUMENT_TARGET and isinstance(error, _DOCUMENT_TARGET):
        return "sldb/missing", str(error), EXIT_MISSING, {}
    return None


def failure_for(error: Exception) -> tuple[str, str, int, dict[str, Any]]:
    """`(type, message, exit, data)` for an exception a primitive let escape."""
    findings = [f.as_dict() for f in getattr(error, "findings", []) if hasattr(f, "as_dict")]
    rejections = jsonable(getattr(error, "rejections", []))
    known = _api_failures(error, rejections) or _os_failures(error) or _store_failures(error, findings)
    if known is not None:
        return known
    if isinstance(error, (api.SLDBValidationError, ValueError, KeyError, TypeError)):
        return "sldb/rejected", str(error), EXIT_REJECTED, {"findings": findings} if findings else {}
    return "sldb/unexpected", str(error), EXIT_UNEXPECTED, {}
