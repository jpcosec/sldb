"""Projection views: evaluate, list, and save ViewDoc projections in an SLDB store."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sldb.views.notations.projection_constants import DIRECTIONS, VIEW_MODEL, VIEWS_DIR, node_id
from sldb.views.notations.projection_edges import collect_edges
from sldb.views.notations.projection_filters import doc_title, is_selected, plan
from sldb.views.notations.projection_save import save_projection_view
from sldb.views.notations.projection_spec import projection_spec
from sldb.views.notations.projection_style import style_with_notation, view_layout
from sldb.views.notations.resolve_documents import resolve_documents
from sldb.views.notations.ring_layout import resolved_layout
from sldb.views.notations.view_error import ViewError

from sldb.stores.documents.runtime_documents import load_runtime_documents
from sldb.store.doc_export_id import export_id_of

def _view_of(view_or_ref: dict[str, Any] | str, documents: list[Any]) -> dict[str, Any]:
    """The view dict: given directly, or read from the `ViewDoc` it names."""
    if not isinstance(view_or_ref, str):
        return dict(view_or_ref)
    target_name = export_id_of(view_or_ref).split(":", 1)[-1]
    found = next((d for d in documents if d.model_name == VIEW_MODEL and d.name == target_name), None)
    if found is None:
        raise ViewError(f"ViewDoc '{view_or_ref}' is not in the store")
    return dict(found.payload or {})


def _result(view: dict[str, Any], selected: dict[str, Any], seen: set, documents: list[Any], relations: list[str]) -> dict[str, Any]:
    """Nodes, edges, layout and renderable spec of the evaluated view."""
    return {
        "view": view,
        "nodes": [
            {"id": key, "model": d.model_name, "name": d.name, "title": doc_title(d), "payload": d.payload}
            for key, d in sorted(selected.items())
        ],
        "edges": [{"source": s, "target": t, "relation_type": r} for s, t, r in sorted(seen)],
        "layout": resolved_layout(view_layout(view, documents)),
        "spec": projection_spec(view, selected, sorted(seen), relations),
    }


def _with_notation(store: Path, view: dict[str, Any], result: dict[str, Any], documents: list[Any], options: tuple) -> dict[str, Any]:
    """The result with the view's notation applied and its `gaps` (empty without notation)."""
    result["gaps"] = []
    if view.get("notation"):
        result["notation"] = style_with_notation(store, view, result, documents, *options)
        result["gaps"] = list(result["notation"].get("gaps") or [])
    return result


def evaluate_projection_view(
    store: Path | str,
    view_or_ref: dict[str, Any] | str,
    pythonpath: str | None = None,
    strict: bool = False,
) -> dict[str, Any]:
    """Evaluates a view (dict or ViewDoc ref) over `store`: `{view, nodes, edges, layout, spec, gaps, [notation]}`.

    `spec` is a component spec (the same shape `notations from-graph` writes) built from this
    view's own selection, `where` entries included, ready to hand to a diagram renderer.

    `gaps` lists `{id, model}` of the documents no glyph of the notation matches; with `strict` such a
    document makes the notation block an `{error}` as before."""
    store_path = Path(store)
    documents = load_runtime_documents(store_path, pythonpath, include_linked=False)
    view = _view_of(view_or_ref, documents)
    entries, relations, direction = plan(view)
    selected = {node_id(d.model_name, d.name): d for d in documents if is_selected(d, entries)}
    result = _result(view, selected, collect_edges(store_path, selected, relations, direction), documents, relations)
    return _with_notation(store_path, view, result, documents, (pythonpath, strict))


def list_projection_views(
    store: Path | str,
    pythonpath: str | None = None,
) -> list[dict[str, Any]]:
    """List all `ViewDoc`s in the store as `[{ref, payload}]`."""
    store_path = Path(store)

    documents = load_runtime_documents(store_path, pythonpath, include_linked=False)
    return [
        {"ref": f"{VIEW_MODEL}:{d.name}", "payload": d.payload}
        for d in sorted(documents, key=lambda d: d.name)
        if d.model_name == VIEW_MODEL
    ]


__all__ = [
    "evaluate_projection_view",
    "list_projection_views",
    "save_projection_view",
    "ViewError",
    "node_id",
]
