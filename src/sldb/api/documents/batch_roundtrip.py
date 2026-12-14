"""A batch payload must be an object its model renders and reads back identically (G4)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sldb.core.exceptions import (
    SLDBValidationError,
)
from sldb.runtime.validation import (
    render_model_markdown,
    validate_model_input_roundtrip,
)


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
