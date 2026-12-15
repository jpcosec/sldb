"""Forma `circle` (hueca) y glifo/icono por tipo de nodo, declarados en la notacion:
una notacion sintetica elige glifo e icono segun atributos del nodo (`event_type`,
`task_type`) con predicados `where`, sin codigo por notacion.
"""

from __future__ import annotations

from pathlib import Path

import yaml

import sldb.api as sldb_api
from sldb.views.notations import SpecSync, resolve_view
from sldb.notations import SHAPES, load_notation

NOTATION = {
    "name": "demo-flow",
    "title": "Demo flow",
    "diagram_type": "activity",
    "layout": {"kind": "graph", "direction": "LR"},
    "glyphs": [
        {"id": "start", "model": "SpecNodeDoc", "where": "has(initial)", "shape": "circle", "label": ""},
        {"id": "timer-event", "model": "SpecNodeDoc", "where": 'event_type = "timer"', "shape": "circle", "label": "{title}", "icon": "inbox"},
        {"id": "message-event", "model": "SpecNodeDoc", "where": 'event_type = "message"', "shape": "circle", "label": "{title}", "icon": "mail"},
        {"id": "user-task", "model": "SpecNodeDoc", "where": 'task_type = "user"', "shape": "rounded-box", "label": "{title}", "icon": "user"},
        {"id": "service-task", "model": "SpecNodeDoc", "where": 'task_type = "service"', "shape": "rounded-box", "label": "{title}", "icon": "server"},
        {"id": "step", "model": "SpecNodeDoc", "shape": "rounded-box", "label": "{title}"},
    ],
    "links": [{"id": "next", "relation": "next"}],
}

SPEC = {
    "id": "flow",
    "title": "Flow",
    "type": "activity",
    "version": "1",
    "data": {
        "start": "wait",
        "steps": {
            "wait": {"label": "Wait", "event_type": "timer", "next": "notify"},
            "notify": {"label": "Notify", "event_type": "message", "next": "review"},
            "review": {"label": "Review", "task_type": "user", "next": "deploy"},
            "deploy": {"label": "Deploy", "task_type": "service"},
        },
    },
}


def _project(tmp_path: Path) -> tuple[Path, Path]:
    sldb_api.init_store(tmp_path)
    (tmp_path / "docs").mkdir(exist_ok=True)
    spec = tmp_path / "docs" / "flow.yml"
    spec.write_text(yaml.safe_dump(SPEC), encoding="utf-8")
    notations = tmp_path / "docs" / "notations"
    notations.mkdir(exist_ok=True)
    notation = notations / "demo-flow.yml"
    notation.write_text(yaml.safe_dump(NOTATION, allow_unicode=True), encoding="utf-8")
    return tmp_path / ".sldb", notation


def test_circle_is_a_known_shape():
    assert "circle" in SHAPES


def test_synthetic_notation_uses_circle_and_picks_glyph_by_type_attribute(tmp_path: Path):
    store, notation_path = _project(tmp_path)
    notation = load_notation(notation_path)
    assert [g.shape for g in notation.glyphs[:3]] == ["circle", "circle", "circle"]

    SpecSync(store).sync(tmp_path / "docs" / "flow.yml", notation=notation_path)
    view = resolve_view(store, "flow")
    nodes = {n["element"]: n for n in view["nodes"]}

    # el evento inicial se dibuja con el circulo hueco nuevo
    assert nodes["__initial"]["shape"] == "circle"
    # cada tipo de nodo recibe su glifo (e icono) por su atributo, sin codigo por notacion
    expected = {
        "wait": ("GlyphDoc:demo-flow.timer-event", "inbox"),
        "notify": ("GlyphDoc:demo-flow.message-event", "mail"),
        "review": ("GlyphDoc:demo-flow.user-task", "user"),
        "deploy": ("GlyphDoc:demo-flow.service-task", "server"),
    }
    for element, (glyph, icon) in expected.items():
        assert nodes[element]["glyph"] == glyph
        assert nodes[element]["style"]["icon"] == icon
    assert len({glyph for glyph, _icon in expected.values()}) == 4
