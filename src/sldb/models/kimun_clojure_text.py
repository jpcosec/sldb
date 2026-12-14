"""Texto Clojure del paquete compilado: strings escapados y símbolos válidos."""

from __future__ import annotations

import re


def clojure_string(value: str) -> str:
    """Format `value` as a safely escaped Clojure string literal."""
    escaped = (
        str(value)
        .replace("\\", "\\\\")
        .replace('"', '\\"')
        .replace("\n", "\\n")
        .replace("\r", "\\r")
        .replace("\t", "\\t")
    )
    return f'"{escaped}"'


def sanitize_symbol(name: str) -> str:
    """Normalize arbitrary Python identifier `name` into a valid Clojure symbol."""
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "-", name.strip().replace("_", "-")).strip("-")
    if not cleaned or cleaned[0].isdigit():
        return f"f-{cleaned or 'unnamed'}"
    return cleaned
