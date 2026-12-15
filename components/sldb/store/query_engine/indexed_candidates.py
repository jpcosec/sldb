"""The indexed candidates of `document_selection`: one SQLite query per store, narrowed by
the selector's own keys (model family, path/name prefixes, an exact ref), so a selection
reads only the rows it can keep.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sldb.store.io import index_documents, load_models_index, load_store_index
from sldb.store.layout import project_root
from sldb.store.query_engine.document_candidates import linked_stores, model_bases


def _glob_prefix(pattern: str | None) -> str | None:
    if not pattern:
        return None
    for idx, ch in enumerate(pattern):
        if ch in "*?[":
            return pattern[:idx] or None
    return pattern


def indexed_candidates(
    store_path: Path,
    include_linked: bool,
    ref: tuple[str | None, str] | None,
    prefix: str | None,
    path_glob: str | None,
    model: str | None,
) -> list[dict[str, Any]]:
    alias = None if ref is None else ref[0]
    stores = [(store_path, None)] + [(p, n) for p, n in linked_stores(store_path) if include_linked or n == alias]
    path_prefix = _glob_prefix(path_glob)
    exact_path = path_glob if path_glob and path_prefix == path_glob else None
    return [row for path, name in stores for row in _query_store_rows(path, name, ref, prefix, path_prefix, exact_path, model)]


def _query_store_rows(
    store_path: Path,
    alias: str | None,
    ref: tuple[str | None, str] | None,
    prefix: str | None,
    path_prefix: str | None,
    exact_path: str | None,
    model: str | None,
) -> list[dict[str, Any]]:
    root = project_root(store_path)
    bases_by_model = _bases_by_model(store_path, root)
    allowed_models, exact_name, name_or_path = _allowed_models(bases_by_model, model, ref)
    raw = index_documents.query_rows(
        store_path, models=allowed_models, path_prefix=path_prefix, name_prefix=prefix,
        exact_name=exact_name, exact_path=exact_path, name_or_path=name_or_path,
    )
    return _candidate_rows(raw, bases_by_model, alias)


def _bases_by_model(store_path: Path, root: Path) -> dict[str, Any]:
    """Model name -> its bases, for every model the store registers."""
    return {
        entry.name: model_bases(store_path, entry, load_models_index(root / entry.models_index))
        for entry in load_store_index(store_path).models
    }


def _allowed_models(bases_by_model: dict, model: str | None, ref) -> tuple[list[str] | None, str | None, str | None]:
    """The models a query may return (`model` and its family, narrowed by a `Model:name` ref)
    and the exact-name / name-or-path filters the ref implies."""
    allowed: list[str] | None = None
    if model is not None:
        allowed = [m for m, bases in bases_by_model.items() if m == model or model in bases]
    exact_name, name_or_path = _ref_filters(ref)
    if ref is not None and ":" in ref[1]:
        m_ref, exact_name = ref[1].split(":", 1)
        allowed = [m_ref] if allowed is None else ([m_ref] if m_ref in allowed else [])
    return allowed, exact_name, name_or_path


def _candidate_rows(raw: list, bases_by_model: dict, alias: str | None) -> list[dict[str, Any]]:
    """Query rows as candidate dicts, qualified by the store's link alias when linked."""
    return [
        {"export_id": f"{m}:{n}" if alias is None else f"{alias}:{m}:{n}", "model": m, "name": n, "path": p, "bases": bases_by_model.get(m, ()), "store": alias}
        for m, n, p in raw
        if m in bases_by_model
    ]


def _ref_filters(ref: tuple[str | None, str] | None) -> tuple[str | None, str | None]:
    if ref is None or ":" in ref[1] or "/" in ref[1]:
        return None, None
    return None, ref[1]
