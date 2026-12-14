"""A tracked document's `content_hash` and per-field hashes, or empties when it no longer extracts.

An empty map means "could not be computed", never "no fields": a consumer comparing
against it has to fall back to the whole document.
"""

from __future__ import annotations

from sldb.store.hashing import hash_fields_with_map


def safe_hashes(model_type: type, text: str) -> tuple[str, dict[str, str]]:
    """`hash_fields_with_map`, or `("", {})` when the document no longer extracts."""
    try:
        return hash_fields_with_map(model_type, text)
    except Exception:
        return "", {}


def safe_hash(model_type: type, text: str) -> str:
    """Only the `content_hash` of `safe_hashes`."""
    return safe_hashes(model_type, text)[0]
