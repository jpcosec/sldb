"""Document references of the one JSON object: require fields, name a doc, spell it two ways."""

from __future__ import annotations

from typing import Any

from .failure import usage
from sldb.store.doc_ref_input import doc_ref_of


def require(request: dict[str, Any], *fields: str) -> None:
    """Every named field present (and not None) in the one JSON object."""
    absent = [f for f in fields if request.get(f) is None]
    if absent:
        raise usage(f"the request is missing {', '.join(absent)}", {"missing": absent})


def _doc_from_text(raw: Any) -> tuple[str, str] | None:
    text = doc_ref_of(str(raw))
    for sep in (":", "/"):
        if sep in text:
            model, _, name = text.partition(sep)
            if model and name:
                return model, name
    return None


def doc_ref(request: dict[str, Any]) -> tuple[str, str]:
    """`(model, name)` from `doc` (`Model:name` or `Model/name`) or from separate `model`/`name` fields."""
    raw = request.get("doc") or request.get("document")
    if raw:
        parsed = _doc_from_text(raw)
        if parsed is not None:
            return parsed
        raise usage(f"a document reference is `Model:name`, not {raw!r}", {"doc": raw})
    model, name = request.get("model"), request.get("name")
    if model and name:
        return str(model), str(name)
    raise usage("name the document with `doc` (`Model:name`) or with `model` and `name`", {})


def slash(doc: tuple[str, str]) -> str:
    """The `Model/name` form the document api functions take."""
    return f"{doc[0]}/{doc[1]}"


def export_id(doc: tuple[str, str]) -> str:
    """The `Model:name` form the edge index and this catalog take."""
    return f"{doc[0]}:{doc[1]}"
