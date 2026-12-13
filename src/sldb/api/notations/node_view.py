"""The view of one node: the first matching glyph, its label, compartments and style."""

from __future__ import annotations

from typing import Any

from pydantic_core import PydanticUndefined

from sldb.api.notations.template_render import lookup, matches, render_keyword, render_template
from sldb.api.notations.view_error import ViewError
from sldb.models.notation.diagram_specs.class_diagram.class_attribute import ClassAttribute
from sldb.models.notation.diagram_specs.class_diagram.class_method import ClassMethod
from sldb.notations.styling import resolve_style

_MEMBER_KEYS = ("visibility", "static", "abstract")


def _member_defaults(model: type) -> dict[str, Any]:
    """Los defaults de `visibility`/`static`/`abstract` tal como los declara el modelo del miembro."""
    return {
        key: field.default
        for key, field in model.model_fields.items()
        if key in _MEMBER_KEYS and field.default is not PydanticUndefined
    }


def _with_member_defaults(path: str, value: Any) -> Any:
    """Compartimento de clase (`attributes`/`methods`): cada miembro dict trae los defaults del modelo que le faltan.

    Los miembros ya resueltos como texto quedan tal cual; lo declarado en el spec nunca se pisa."""
    models = {"attributes": ClassAttribute, "methods": ClassMethod}
    model = models.get(path.rsplit(".", 1)[-1])
    if model is None or not isinstance(value, list):
        return value
    defaults = _member_defaults(model)
    return [{**defaults, **item} if isinstance(item, dict) else item for item in value]


def pick_glyph(payload: dict[str, Any], glyphs: list[dict], model: str) -> dict | None:
    """The first glyph of `model` whose `where` matches, or None."""
    for glyph in glyphs:
        if glyph["payload"]["model"] == model and matches(glyph["payload"].get("where", ""), payload):
            return glyph
    return None


def _pick_glyph(ref: str, payload: dict[str, Any], glyphs: list[dict], model: str) -> dict:
    """The first glyph of `model` whose `where` matches, or ViewError."""
    glyph = pick_glyph(payload, glyphs, model)
    if glyph is not None:
        return glyph
    raise ViewError(f"no glyph of the notation matches {ref} (the last glyph of a model must have no `where`)")


def _compartments(gp: dict[str, Any], payload: dict[str, Any]) -> list[dict[str, Any]]:
    """The non-empty compartments the glyph declares, with their items."""
    found = [(path, _with_member_defaults(path, lookup(payload, path))) for path in gp.get("compartments") or []]
    return [
        {"path": path, "items": value if isinstance(value, list) else [value]}
        for path, value in found
        if value not in (None, [], {}, "")
    ]


def _markers(markers: list[dict], model: str, payload: dict[str, Any]) -> list[dict[str, Any]]:
    """The markers of `model` whose `where` matches the payload."""
    return [
        {"id": m["id"], "shape": m["shape"]}
        for m in markers
        if m.get("model", "SpecNodeDoc") == model and matches(m.get("where", ""), payload)
    ]


def _identity(ref: str, payload: dict[str, Any]) -> dict[str, Any]:
    """The document's own fields."""
    return {
        "doc": ref,
        "element": payload.get("element", ""),
        "title": payload.get("title", ""),
        "kind": payload.get("kind", ""),
        "collection": payload.get("collection", ""),
        "data": dict(payload.get("data") or {}),
    }


def _glyph_fields(glyph: dict, payload: dict[str, Any]) -> dict[str, Any]:
    """The fields the matching glyph contributes; `label: ""` means no label, only absence falls back to {title}."""
    gp = glyph["payload"]
    label = "{title}" if gp.get("label") is None else gp["label"]
    return {
        "glyph": glyph["ref"],
        "shape": gp.get("shape", ""),
        "function": gp.get("function", ""),
        "label": render_template(label, payload),
        "label_style": gp.get("label_style", ""),
        "keyword": render_keyword(gp.get("keyword", ""), payload),
    }


def node_view(
    ref: str,
    payload: dict[str, Any],
    glyphs: list[dict],
    markers: list[dict],
    model: str = "SpecNodeDoc",
    spec_kinds: dict | None = None,
    palette: dict | None = None,
) -> dict[str, Any]:
    """The resolved node: glyph, label, compartments, markers, refs and style (glyph > spec kinds > palette)."""
    glyph = _pick_glyph(ref, payload, glyphs, model)
    gp = glyph["payload"]
    return {
        **_identity(ref, payload),
        **_glyph_fields(glyph, payload),
        "compartments": _compartments(gp, payload),
        "markers": _markers(markers, model, payload),
        "refs": list(payload.get("refs") or []) + list(payload.get("atom_refs") or []),
        "style": resolve_style(gp, str(payload.get("kind") or ""), spec_kinds, palette),
    }
