"""Extract a payload from Markdown already read, without touching any store."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sldb.core.exceptions import SLDBValidationError
from sldb.runtime.validation import extract_model_data


def extract_payload(model_type: type, markdown: str) -> dict[str, Any]:
    """The payload `model_type`'s template extracts from `markdown`.

    Args:
        model_type: A StructuredNLDoc subclass.
        markdown: The document text, already read by the caller.
    """
    return extract_model_data(model_type, markdown)


def extract_payload_file(model_type: type, node: str, path: Path) -> dict[str, Any] | None:
    """The payload of the file at `path` (`None` when it does not exist), or the one validation
    error when the model rejects what is on disk: a write is judged by its before state too."""
    try:
        return extract_model_data(model_type, path.read_text(encoding="utf-8")) if path.is_file() else None
    except Exception as exc:  # noqa: BLE001 - a model rejection (pydantic) leaves as the one validation error
        raise SLDBValidationError(f"{node}: the document on disk does not validate under {model_type.__name__}: {exc}") from exc
