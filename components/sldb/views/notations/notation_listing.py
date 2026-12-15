"""The notations and palettes available: the NotationDocs in a store, plus builtin palettes."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sldb.notations.palette import builtin_palettes

from sldb.stores.documents.runtime_documents import load_runtime_documents

def store_notation_refs(store: Path | str, pythonpath: str | None) -> list[str]:
    """`NotationDoc:<name>` of the notations in the store; empty if it cannot be read."""
    try:

        docs = load_runtime_documents(Path(store), pythonpath, include_linked=False)
        return [f"NotationDoc:{d.name}" for d in docs if d.model_name == "NotationDoc"]
    except Exception:
        return []


def _standard_of(raw: Any) -> dict[str, Any] | None:
    if isinstance(raw, dict) and isinstance(raw.get("name"), str) and raw["name"].strip():
        return {"name": raw["name"], "version": raw.get("version")}
    return None


def _doc_standard(d: Any) -> dict[str, Any] | None:
    if d.model_name != "NotationDoc":
        return None
    return _standard_of(getattr(d.payload, "get", lambda *_: None)("standard"))


def _store_standards(store: Path | str, pythonpath: str | None) -> dict[str, dict[str, Any]]:
    try:

        docs = load_runtime_documents(Path(store), pythonpath, include_linked=False)
        found = {f"NotationDoc:{d.name}": _doc_standard(d) for d in docs}
    except Exception:
        return {}
    return {ref: std for ref, std in found.items() if std}


def notation_standards(store: Path | str, pythonpath: str | None) -> dict[str, dict[str, Any]]:
    """`{<notation ref>: {name, version}}` for the store notations that declare a standard."""
    return _store_standards(store, pythonpath)


def list_notations(store: Path | str, pythonpath: str | None) -> dict[str, Any]:
    """`{builtin_palettes, store_notations}`, plus `standards` when a notation declares one."""
    out: dict[str, Any] = {
        "builtin_palettes": sorted(builtin_palettes()),
        "store_notations": store_notation_refs(store, pythonpath),
    }
    standards = notation_standards(store, pythonpath)
    if standards:
        out["standards"] = standards
    return out
