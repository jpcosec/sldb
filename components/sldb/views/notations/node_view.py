"""The view of one node: the first matching glyph, its label, compartments and style."""

from __future__ import annotations

from typing import Any

from sldb.views.notations.encoding_view import applied_encodings
from sldb.views.notations.node_member_defaults import with_member_defaults
from sldb.views.notations.template_render import lookup, matches, render_keyword, render_template
from sldb.views.notations.view_error import ViewError
from sldb.notations.styling import resolve_style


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
    found = [(path, with_member_defaults(path, lookup(payload, path))) for path in gp.get("compartments") or []]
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


def _glyph_fields(glyph: dict, payload: dict[str, Any], applied: dict[str, Any] | None = None, stroke_style: str = "solid") -> dict[str, Any]:
    """The fields the matching glyph contributes; `label: ""` means no label, only absence falls back to {title}."""
    gp = glyph["payload"]
    label = "{title}" if gp.get("label") is None else gp["label"]
    return {
        "glyph": glyph["ref"], "shape": (applied or {}).get("shape") or gp.get("shape", ""),
        "stroke_style": stroke_style,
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
    encodings: list[dict] | None = None,
) -> dict[str, Any]:
    """Resolved node (precedence: explicit glyph > encodings > spec kinds > palette)."""
    glyph = _pick_glyph(ref, payload, glyphs, model)
    gp = glyph["payload"]
    style, stroke_style, applied = _node_style(gp, payload, spec_kinds, palette, encodings)
    return {
        **_identity(ref, payload),
        **_glyph_fields(glyph, payload, applied, stroke_style),
        "compartments": _compartments(gp, payload),
        "markers": _markers(markers, model, payload),
        "refs": list(payload.get("refs") or []) + list(payload.get("atom_refs") or []), "style": style,
    }


def _node_style(gp: dict, payload: dict, spec_kinds: dict | None, palette: dict | None, encodings: list[dict] | None) -> tuple[dict[str, Any], str, dict[str, Any]]:
    """Style with encodings applied, plus (`stroke_style`, `applied`); default `solid` stays out of `style`."""
    applied = applied_encodings(gp, payload, encodings)
    encoding = {k: v for k, v in applied.items() if k != "shape"} or None
    glyph = {**gp, "stroke_style": ""} if "stroke_style" in applied else gp
    style = resolve_style(glyph, str(payload.get("kind") or ""), spec_kinds, palette, encoding)
    stroke_style = style.get("stroke_style") or applied.get("stroke_style") or gp.get("stroke_style") or "solid"
    return style, stroke_style, applied
