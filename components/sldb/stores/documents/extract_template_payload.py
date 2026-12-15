"""Extract a payload from Markdown by template alone, without touching any store."""

from __future__ import annotations

from typing import Any

from sldb.core.template_payload import extract_payload


def extract_template_payload(template: str, markdown: str) -> dict[str, Any]:
    """The payload `template` extracts from `markdown`, with no model class.

    Args:
        template: The template text (a model's ``__template__``).
        markdown: The document text, already read by the caller.
    """
    return extract_payload(template, markdown)
