"""A document named by its canonical address (`[store:]st/Model/name`) or by its export id
(`[store:]Model:name`): both name the same document (AD10). The export id is the key the
in-memory readers index documents by, so the canonical form is read into it on the way in."""

from __future__ import annotations

import re

_STORE = r"[A-Za-z0-9][A-Za-z0-9._-]*"
_MODEL = r"[A-Za-z_][A-Za-z0-9_]*"
_CANONICAL_DOC = re.compile(rf"^(?:({_STORE}):)?st/({_MODEL})/([^\s/:@#]+)$")


def is_canonical_doc(ref: str) -> bool:
    """Whether `ref` is the canonical address of a whole document."""
    return isinstance(ref, str) and _CANONICAL_DOC.match(ref) is not None


def export_id_of(ref: str) -> str:
    """The export id of a document's canonical address; any other text comes back unchanged."""
    match = _CANONICAL_DOC.match(ref) if isinstance(ref, str) else None
    if match is None:
        return ref
    store, model, name = match.groups()
    return f"{store + ':' if store else ''}{model}:{name}"
