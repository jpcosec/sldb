"""Estilo de un elemento: precedencia glifo > `style.kinds` del spec > paleta, a `{light, dark}`."""

from __future__ import annotations

from functools import lru_cache
from typing import Any

from sldb.notations.color_resolution import resolve_color
from sldb.notations.palette_files import load_palette
from sldb.ports.process_caches import register_process_cache

PROPERTIES = ("fill", "stroke", "font", "icon")
_ALL_PROPERTIES = PROPERTIES + ("stroke_style",)


@lru_cache(maxsize=1)
def _builtin_default() -> dict[str, Any]:
    palette = load_palette()
    return {
        "name": palette.name,
        "colors": {k: v.model_dump() for k, v in palette.colors.items()},
        "kinds": {k: v.model_dump() for k, v in palette.kinds.items()},
        "icon_set": palette.icon_set.model_dump(),
        "ink": palette.ink.model_dump(),
    }
register_process_cache("notations.styling._builtin_default", _builtin_default)


def _value(prop: str, raw: str, tokens: dict[str, Any], where: str) -> Any:
    if prop in ("icon", "stroke_style"):
        return raw
    return resolve_color(raw, tokens, where)


def _layers(glyph: dict, kind: str, spec_kinds: dict | None, palette: dict | None, encoding: dict | None = None) -> list[tuple[str, dict]]:
    """Capas por precedencia: glifo explicito > encoding > spec > paleta."""
    kinds = dict((palette or {}).get("kinds") or {})
    layers: list[tuple[str, dict]] = [("glyph", {p: glyph.get(p) for p in _ALL_PROPERTIES})]
    if glyph.get("kind"):
        layers.append(("glyph", dict(kinds.get(glyph["kind"]) or _builtin_default()["kinds"].get(glyph["kind"]) or {})))
    if encoding: layers.append(("encoding", dict(encoding)))
    if spec_kinds and kind in spec_kinds:
        layers.append(("spec", dict(spec_kinds[kind])))
    if palette is not None and kind in kinds:
        layers.append(("palette", dict(kinds[kind])))
    return layers


def _resolve_prop(prop: str, layers: list[tuple[str, dict]], tokens: dict[str, Any]):
    """`(valor, capa)` de la primera capa que define `prop`, o None."""
    for layer, values in layers:
        if values.get(prop):
            raw = values[prop] if isinstance(values[prop], dict) else str(values[prop])
            return _value(prop, raw, tokens, f"{layer} {prop}"), layer
    return None


def _resolve_all(layers: list[tuple[str, dict]], tokens: dict[str, Any]) -> dict[str, Any]:
    """Cada propiedad resuelta por la primera capa que la define, mas su `source`."""
    out: dict[str, Any] = {}
    source: dict[str, str] = {}
    for prop in _ALL_PROPERTIES:
        found = _resolve_prop(prop, layers, tokens)
        if found and not (prop == "stroke_style" and found == ("solid", "glyph")):
            out[prop], source[prop] = found
    if out:
        out["source"] = source
    return out


def resolve_style(glyph: dict[str, Any] | None, kind: str, spec_kinds: dict[str, dict] | None,
                  palette: dict[str, Any] | None, encoding: dict[str, Any] | None = None) -> dict[str, Any]:
    """`{fill, stroke, font, icon, stroke_style, source}` de un elemento; `source` dice la capa.
    `font` es el color de fuente resuelto a `{light, dark}` como `fill`/`stroke`; `stroke_style`
    (`solid|dashed|open`) y el resto de `encoding` son tokens tal cual. Precedencia:
    glifo explicito > `encoding` > `style.kinds` del spec > paleta.
    `label`, cuando una capa lo declara, es el texto de leyenda del kind (no es visual)."""
    tokens = dict((palette or _builtin_default()).get("colors") or {})
    layers = _layers(glyph or {}, kind, spec_kinds, palette, encoding)
    out = _resolve_all(layers, tokens)
    label = next((str(values["label"]) for _, values in layers if values.get("label")), "")
    if label:
        out["label"] = label
    return out


def resolve_line_color(link: dict[str, Any] | None, palette: dict[str, Any] | None) -> dict[str, str] | None:
    """El color de la linea de un link (`{light, dark}`) o None si no lo define."""
    color = (link or {}).get("color")
    if not color:
        return None
    tokens = dict((palette or _builtin_default()).get("colors") or {})
    return resolve_color(color if isinstance(color, dict) else str(color), tokens, "link color")


__all__ = ["PROPERTIES", "resolve_style", "resolve_line_color"]
