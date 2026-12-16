"""The complete payloads a view reads for just the documents that need them (GD25)."""

from __future__ import annotations

from typing import Any, Callable


def missing_payloads(found: list[dict[str, Any]], payloads: list[dict[str, Any]], fields: list[str], payloads_for: Callable[[list[dict[str, str]]], dict[str, dict[str, Any]]] | None) -> dict[str, dict[str, Any]]:
    """The complete payloads of just the documents naming a field their projection lacks
    (only tracked ones: an entry with `_tracked` False is skipped); empty with `*`."""
    if payloads_for is None or "*" in fields:
        return {}
    needing = [one for one, payload in zip(found, payloads)
               if one.get("_tracked", True) and any(name not in payload for name in fields)]
    return payloads_for(needing) if needing else {}
