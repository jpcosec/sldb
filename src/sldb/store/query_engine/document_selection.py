"""Choosing tracked documents by selector: the one rule `sldb.api.select_documents`,
`glob_structural` and `find_structural` share (GD23, plan generalizar-desde-deskops).

Candidates come from the documents indexes alone (no model import, no extraction); `model`
reads each model index's `base_models` (an inherited entry, its owner's); `where` is evaluated
on the edge index's payload projection with the store's own evaluator (`findings` over
`index_view`). A linked store is read only when `include_linked` asks for every direct link,
or when the `ref` names that link explicitly (`alias:name`); links of links are never read.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Callable

from sldb.store.query_engine.document_candidates import candidates
from sldb.store.query_engine.indexed_candidates import indexed_candidates
from sldb.store.query_engine.document_selection_filters import keep_matching, prefix_tier

ROW_KEYS = ("export_id", "model", "name", "path")


def select_rows(
    store_path: Path, *, ref: tuple[str | None, str] | None = None, prefix: str | None = None,
    path_glob: str | None = None, model: str | None = None, where: str | None = None,
    include_linked: bool = False, expect: str = "many", model_type_of: Callable[..., Any] | None = None,
) -> list[dict[str, str]]:
    """`{export_id, model, name, path}` of the documents every given key keeps (a conjunction).

    Args:
        store_path: The store's `.sldb` directory.
        ref: `(link alias or None, reference)`: the reference names the document by name,
            tracked path, `Model/name` or `Model:name` inside that store.
        prefix: Name prefix. With `expect="one"` an exact name wins over the prefix matches.
        path_glob: Shell pattern over the path relative to the project root (`**` recursive).
        model: A model name; its whole family (the model and every model extending it) is kept.
        where: A predicate of `docs/architecture/rules-language.md` over the payload projection.
        include_linked: Also read every store linked directly to this one.
        expect: `"many"` (every match) or `"one"` (the prefix rule narrows to an exact name).
        model_type_of: `(model_ref, project_root) -> class | None` for the edge index composer.

    Returns:
        The local store's rows by path, then each linked store's (by alias, then path).
    """
    if ref is not None or prefix is not None or path_glob is not None:
        rows = indexed_candidates(store_path, include_linked, ref, prefix, path_glob, model)
    else:
        rows = candidates(store_path, include_linked, None if ref is None else ref[0])
    rows = keep_matching(store_path, rows, ref, path_glob, model, where, model_type_of)
    return [{key: row[key] for key in ROW_KEYS} for row in prefix_tier(rows, prefix, expect)]
