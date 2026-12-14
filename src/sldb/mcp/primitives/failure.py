"""A primitive's classified refusal (`PrimitiveFailure`) and its JSON shaping helpers."""

from __future__ import annotations

from pathlib import Path
from typing import Any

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
