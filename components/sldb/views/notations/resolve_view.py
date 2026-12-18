"""The view of a SpecDoc according to its notation, ready to draw."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sldb.views.notations.resolve_documents import resolve_documents
from sldb.views.notations.store_docs import load_docs
from sldb.views.notations.view_error import ViewError
from sldb.store.doc_export_id import export_id_of

_DIRECTIONS = ("TB", "LR", "BT", "RL")


def _same_type(notation_ref: str, notation: dict, sp: dict, spec_ref: str) -> None:
    """ViewError if the notation draws another diagram type than the spec."""
    found = notation["payload"].get("diagram_type")
    if found != sp.get("diagram_type"):
        raise ViewError(f"{notation_ref} draws `{found}` specs and {spec_ref} is a `{sp.get('diagram_type')}` spec")


def _notation_ref(docs: dict, sp: dict, spec_ref: str) -> str:
    """The notation ref of the spec, checked to exist and to match its diagram type."""
    notation_ref = export_id_of(sp.get("notation") or "")
    if not notation_ref:
        raise ViewError(f"{spec_ref} has no notation; sync it with `sldb notations sync --notation <name>`")
    notation = docs.get(notation_ref)
    if notation is None:
        raise ViewError(f"{spec_ref} points at {notation_ref}, which is not in the store")
    _same_type(notation_ref, notation, sp, spec_ref)
    return notation_ref


def resolve_view(store: Path | str, spec_ref: str, pythonpath: str | None = None, strict: bool = False) -> dict[str, Any]:
    """The view of a spec according to its notation, ready to draw; ViewError if spec or notation is unusable.

    Documents no glyph matches are listed in `gaps`; with `strict` they raise ViewError. The spec's
    `data.direction` (TB, LR, BT or RL), when it declares one, overrides the notation layout's direction."""
    store_path = Path(store)
    docs = load_docs(store_path, pythonpath)
    spec_ref = _spec_ref(spec_ref)
    if spec_ref not in docs:
        raise ViewError(f"{spec_ref} is not in the store")
    sp = docs[spec_ref]["payload"]
    view = _resolve_spec_view(store_path, docs, _notation_ref(docs, sp, spec_ref), sp, strict)
    return {"spec": spec_ref, "title": sp.get("title", ""), "diagram_type": sp.get("diagram_type", ""), "style": sp.get("style"), **view}


def _spec_ref(spec_ref: str) -> str:
    """La ref `SpecDoc:` del spec, con el prefijo si el llamante lo omitió."""
    spec_ref = export_id_of(spec_ref)
    return spec_ref if spec_ref.startswith("SpecDoc:") else f"SpecDoc:{spec_ref}"


def _resolve_spec_view(store_path: Path, docs: dict, notation_ref: str, sp: dict, strict: bool) -> dict:
    """La vista resuelta del spec, con la dirección que su `data` declara sobre el layout de la notación."""
    view = resolve_documents(store_path, notation_ref, list(sp.get("nodes") or []), spec_style=sp.get("style"), docs=docs, strict=strict)
    direction = (sp.get("data") or {}).get("direction")
    if direction in _DIRECTIONS:
        # La dirección que declara el spec manda sobre la del layout de la notación.
        view["layout"] = {**dict(view.get("layout") or {}), "direction": direction}
    return view
