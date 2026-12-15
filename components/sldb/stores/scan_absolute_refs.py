"""Absolute machine paths held in a document's declared reference fields, and their rewrite.

A declared reference field (`__references__`, `__containment__`, `__reference_models__`,
`__compositions__`) that holds `/home/alguna-maquina/.../n.md` names that machine and that
checkout: no other machine can resolve it. `stores check` reports each such value; the
rewrite (`stores check --apply`) replaces it with the form any machine resolves:

* under this project's root: relative to it, with no prefix;
* under a linked store's root: `<link>:<path inside it>` -- the link read through
  `sldb.store.link_path.resolve_link`, so a link whose recorded path is gone on this
  machine still resolves to the store this machine's catalog knows under the link's name;
* a path that does not exist here (written on another machine): rewritten only when what
  follows the folder holding this project (the ecosystem folder) names exactly one
  candidate root without ambiguity.

Anything else stays reported, with the reason it cannot be rewritten. The rules mirror the
desk doctor that first implemented this scan, minus its desk-specific forms: here a
neighbour is a linked store, named by its link, not by a registry of repositories.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any
from sldb.stores.absolute_path_placing import path_candidates, resolve_absolute

CODE = "store/absolute-path"


def reference_fields(model_type: Any) -> list[str]:
    """The fields `model_type` declares as holding references to other documents or paths."""
    declared = ("__containment__", "__references__", "__reference_models__", "__compositions__")
    names = [name for attr in declared for name in (getattr(model_type, attr, None) or ())]
    return list(dict.fromkeys(names))


def looks_absolute(value: str) -> bool:
    """Whether `value` is written as an absolute path (not a URL, a `Model:name` id or prose)."""
    text = value.strip()
    if not text.startswith("/") or text.startswith("//") or re.search(r"\s", text) or len(text) < 2:
        return False
    return "/" in text[1:] or Path(text).exists()


def scan_absolute_refs(store_path: Path, project_root: Path, pythonpath: str | None = None) -> list[dict[str, Any]]:
    """One entry per absolute path in a declared reference field of a tracked document.

    Each entry is `{document, model, path, field, index, value, replacement, reason}`:
    `index` is the position when the field holds a list, else None; `replacement` is the
    value to write, or None with `reason` saying why it cannot be decided.
    """
    from sldb.stores.schema.model_registry.model_reference import resolve_model_ref
    from sldb.store.query import load_runtime_documents

    root = Path(project_root).resolve()
    candidates = path_candidates(store_path, root)
    docs = load_runtime_documents(store_path, resolve_model_ref, pythonpath, accepted_only=True)
    return [entry for doc in docs if doc.model_type is not None and isinstance(doc.payload, dict) for entry in _absolute_refs(doc, root, candidates)]


def _absolute_refs(doc: Any, root: Path, candidates: Any) -> list[dict[str, Any]]:
    """The absolute paths in one document's reference fields, each with its replacement or why there is none."""
    found = []
    for field in reference_fields(doc.model_type):
        for index, value in _values(doc.payload.get(field)):
            if looks_absolute(value):
                replacement, reason = resolve_absolute(root, candidates, value)
                found.append({"document": doc.name, "model": doc.model_name, "path": doc.path, "field": field, "index": index, "value": value.strip(), "replacement": replacement, "reason": reason, "payload": doc.payload})
    return found


def _values(value: Any) -> list[tuple[int | None, str]]:
    """A reference field's values as `(index, text)`; a scalar holds one, a list one per item."""
    if isinstance(value, list):
        return [(i, item.strip()) for i, item in enumerate(value) if isinstance(item, str) and item.strip()]
    return [(None, value.strip())] if isinstance(value, str) and value.strip() else []


__all__ = ["CODE", "looks_absolute", "reference_fields", "scan_absolute_refs"]
