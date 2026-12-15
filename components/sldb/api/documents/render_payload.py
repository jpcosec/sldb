"""Render a payload to Markdown through its model, without touching any store."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sldb.runtime.validation import render_model_markdown


def render_payload(model_type: type, payload: dict[str, Any], ref_root: Path | None = None) -> str:
    """The Markdown `model_type`'s template renders from `payload` (the symmetric of `extract_payload`).

    Composition refs resolve against `ref_root` when given.
    """
    return render_model_markdown(model_type, payload, ref_root)
