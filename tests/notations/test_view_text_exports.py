"""La vista resuelta trae lo que los exportes de texto necesitan (tarea view-text-exports):
defaults de miembro de clase en los compartimentos, grupos de actividad como nodos con su
contencion, profundidad y spans de matriz, y `font` en el style resuelto de un kind."""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml

import sldb.api as sldb_api
from sldb.api.notations import SpecSync, resolve_view, spec_style_kinds, validate_spec
from sldb.models.notation.diagram_specs.loader import load
from sldb.notations import load_palette, resolve_style
from sldb.notations.exceptions import InvalidColorError
from tests.notations.synthetic_notations import write_notation


def _project(tmp_path: Path, spec: dict, notation_key: str) -> Path:
    sldb_api.init_store(tmp_path)
    (tmp_path / "docs").mkdir(exist_ok=True)
    path = tmp_path / "docs" / "spec.yml"
    path.write_text(yaml.safe_dump(spec, allow_unicode=True), encoding="utf-8")
    SpecSync(tmp_path / ".sldb").sync(path, notation=write_notation(tmp_path / "notations", notation_key))
    return tmp_path / ".sldb"


def test_class_compartments_carry_member_defaults(tmp_path):
    store = _project(tmp_path, {
        "id": "animals", "title": "Animals", "type": "class", "version": "1",
        "data": {"classes": {"Animal": {
            "attributes": [
                {"name": "name", "type": "str"},
                {"name": "count", "type": "int", "visibility": "private", "static": True},
            ],
            "methods": [
                {"name": "speak", "returns": "str"},
                {"name": "move", "visibility": "protected", "abstract": True, "static": True},
            ],
        }}},
    }, "demo-class")
    (node,) = resolve_view(store, "animals")["nodes"]
    compartments = {c["path"]: c["items"] for c in node["compartments"]}
    assert compartments["data.attributes"] == [
        {"name": "name", "type": "str", "visibility": "public", "static": False},
        {"name": "count", "type": "int", "visibility": "private", "static": True},
    ]
    assert compartments["data.methods"] == [
        {"name": "speak", "returns": "str", "visibility": "public", "abstract": False, "static": False},
        {"name": "move", "visibility": "protected", "abstract": True, "static": True},
    ]


def test_activity_groups_are_nodes_containing_their_steps(tmp_path):
    store = _project(tmp_path, {
        "id": "flow", "title": "Flow", "type": "activity", "version": "1",
        "data": {
            "start": "a",
            "steps": {
                "a": {"label": "A", "group": "collect", "next": "b"},
                "b": {"label": "B", "group": "collect", "next": "c"},
                "c": {"label": "C"},
            },
            "groups": {"collect": {"label": "Collect", "tone": "success", "detail": "long text"}},
        },
    }, "demo-activity")
    view = resolve_view(store, "flow")
    nodes = {n["element"]: n for n in view["nodes"]}
    group = nodes["collect"]
    assert group["collection"] == "groups" and group["title"] == "Collect"
    assert group["glyph"] == "GlyphDoc:demo-activity.group"
    assert group["data"]["tone"] == "success" and group["data"]["detail"] == "long text"
    nests = sorted(
        (l["source"].split(".")[-1], l["target"].split(".")[-1])
        for l in view["links"] if l["draw"] == "nest"
    )
    assert nests == [("collect", "a"), ("collect", "b")]
    assert view["skipped"] == []


def test_matrix_nodes_carry_depth_and_stage_spans(tmp_path):
    store = _project(tmp_path, {
        "id": "mat", "title": "Matrix", "type": "component_view_matrix", "version": "1",
        "data": {
            "views": [{"id": "q", "label": "Quotation", "stages": [
                {"id": "browse"}, {"id": "client"}, {"id": "basket"}, {"id": "validation"}, {"id": "done"},
            ]}],
            "components": [{
                "name": "Root", "stages": {"q": ["browse", "client", "basket"]},
                "children": [{"name": "Leaf", "stages": {"q": ["basket", "done"]}}],
            }],
        },
    }, "demo-matrix")
    nodes = {n["element"]: n for n in resolve_view(store, "mat")["nodes"]}
    assert nodes["Root"]["data"]["depth"] == 1
    assert nodes["Leaf"]["data"]["depth"] == 2
    assert nodes["Root"]["data"]["spans"] == [
        {"view": "q", "start_stage": "browse", "end_stage": "basket", "start_order": 1, "end_order": 3},
    ]
    # `basket` y `done` no son contiguas en la vista: dos spans de una etapa
    assert nodes["Leaf"]["data"]["spans"] == [
        {"view": "q", "start_stage": "basket", "end_stage": "basket", "start_order": 3, "end_order": 3},
        {"view": "q", "start_stage": "done", "end_stage": "done", "start_order": 5, "end_order": 5},
    ]


def test_font_of_style_kinds_reaches_the_resolved_style():
    kinds = spec_style_kinds({"style": {"kinds": {"database": {"font": "#112233", "plantuml": {"font": "red"}}}}})
    assert kinds == {"database": {"font": "#112233"}}
    palette = {"colors": {k: v.model_dump() for k, v in load_palette().colors.items()},
               "kinds": {k: v.model_dump() for k, v in load_palette().kinds.items()}}
    style = resolve_style({}, "database", kinds, palette)
    assert style["font"] == {"light": "#112233", "dark": "#112233"}
    assert style["source"]["font"] == "spec"


def test_font_of_style_kinds_is_validated_as_a_color(tmp_path):
    path = tmp_path / "spec.yml"
    path.write_text(yaml.safe_dump({
        "id": "kinds", "title": "Kinds", "type": "component", "version": "1",
        "data": {"nodes": {"db": {"label": "DB", "kind": "database"}}},
        "style": {"kinds": {"database": {"font": "blue"}}},
    }), encoding="utf-8")
    with pytest.raises(InvalidColorError):
        validate_spec(load(path))


def test_the_spec_direction_overrides_the_notation_layout_direction(tmp_path):
    spec = {"id": "dir", "title": "Dir", "type": "class", "version": "1",
            "data": {"direction": "LR", "classes": {"A": {"attributes": []}}}}
    store = _project(tmp_path, spec, "demo-class")
    assert resolve_view(store, "dir")["layout"]["direction"] == "LR"


def test_without_a_spec_direction_the_layout_keeps_the_notation_one(tmp_path):
    spec = {"id": "nodir", "title": "NoDir", "type": "class", "version": "1",
            "data": {"classes": {"A": {"attributes": []}}}}
    store = _project(tmp_path, spec, "demo-class")
    layout = resolve_view(store, "nodir")["layout"]
    assert layout.get("direction") != "LR"
