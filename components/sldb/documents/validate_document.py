"""Validate Markdown already read against its model, without touching any store."""

from __future__ import annotations

from typing import Any

from sldb.runtime.validation import validate_model_input_roundtrip


def validate_document(model: type, markdown: str) -> tuple[bool, dict[str, Any]]:
    """Whether `markdown` round-trips through `model`'s template.

    Args:
        model: A StructuredNLDoc subclass.
        markdown: The document text, already read by the caller.
    """
    return validate_model_input_roundtrip(model, markdown)
