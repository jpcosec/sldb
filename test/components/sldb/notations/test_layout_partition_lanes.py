"""Layout partition-lanes con `by` en NotationDoc y en la vista resuelta."""

from __future__ import annotations

from pathlib import Path

import pytest

import sldb.api as api
from sldb.api import resolve_view, sync_notation, sync_palette
from sldb.views.notations import load_spec, sync_spec, validate_spec
from sldb.notations.notation_spec import NotationSpec

_GLYPH = {"id": "box", "title": "Box", "model": "SpecNodeDoc", "shape": "class-box", "label": "{title}"}


def _spec(layout: dict) -> NotationSpec:
    return NotationSpec(name="lanes-n", diagram_type="class", layout=layout, glyphs=[_GLYPH])


def test_partition_lanes_with_valid_by():
    assert _spec({"kind": "partition-lanes", "by": " lane "}).layout == {"kind": "partition-lanes", "by": "lane"}


def test_partition_lanes_without_by():
    assert _spec({"kind": "partition-lanes"}).layout == {"kind": "partition-lanes"}


def test_by_with_other_kind_rejected():
    with pytest.raises(ValueError, match="layout.by only applies to kind partition-lanes"):
        _spec({"kind": "graph", "by": "lane"})


@pytest.mark.parametrize("by", ["   ", "", 3])
def test_by_empty_or_not_str_rejected(by):
    with pytest.raises(ValueError, match="layout.by must be a non-empty field name"):
        _spec({"kind": "partition-lanes", "by": by})


def test_resolved_view_keeps_kind_and_by(tmp_path: Path):
    root = tmp_path / "project"
    root.mkdir()
    store = root / ".sldb"
    api.init_store(root)
    sync_palette(store, "default")
    notation = tmp_path / "lanes-n.yml"
    notation.write_text(
        "name: lanes-n\ntitle: Lanes\ndiagram_type: class\n"
        "layout: {kind: partition-lanes, by: lane}\n"
        "glyphs:\n  - id: box\n    title: Box\n    model: SpecNodeDoc\n    shape: class-box\n    label: \"{title}\"\n",
        encoding="utf-8",
    )
    sync_notation(store, notation)
    api.create_document(
        store, "SpecDoc", root / "sldb" / "specs" / "s.md",
        {"id": "s", "title": "S", "diagram_type": "class", "version": "1", "spec_path": "s.yml",
         "sha256": "x", "notation": "NotationDoc:lanes-n", "nodes": [], "category": "diagram",
         "nav": "", "summary": "", "style": {}, "description": ""},
        name="s",
    )
    view = resolve_view(store, "SpecDoc:s")
    assert view["layout"]["kind"] == "partition-lanes"
    assert view["layout"]["by"] == "lane"


def test_component_partition_and_x_keys_reach_resolved_view(tmp_path: Path):
    """Un spec de componentes con `partition` (y un `x-*`) por nodo sincroniza sin error y la
    vista resuelta expone ese campo por nodo (`data.*`, como los pasos de actividad), para que
    un layout `partition-lanes` con `by: partition` lo pueda leer."""
    root = tmp_path / "project"
    root.mkdir()
    store = root / ".sldb"
    api.init_store(root)
    sync_palette(store, "default")
    notation = tmp_path / "lanes-comp.yml"
    notation.write_text(
        "name: lanes-comp\ntitle: LanesComp\ndiagram_type: component\n"
        "layout: {kind: partition-lanes, by: partition}\n"
        "glyphs:\n  - id: box\n    title: Box\n    model: SpecNodeDoc\n    shape: class-box\n    label: \"{title}\"\n",
        encoding="utf-8",
    )
    sync_notation(store, notation)
    spec = root / "comp.yml"
    spec.write_text(
        "id: comp\ntitle: Comp\ntype: component\nversion: '1'\ndata:\n"
        "  nodes:\n"
        "    a:\n      label: A\n      partition: Capa1\n      x-capa: uno\n"
        "    b:\n      label: B\n      partition: Capa2\n"
        "  edges:\n    - {from: a, to: b, relation: uses}\n",
        encoding="utf-8",
    )
    sync_spec(store, spec, notation="lanes-comp", validate=lambda p: validate_spec(load_spec(p)))
    view = resolve_view(store, "SpecDoc:comp")
    assert view["layout"] == {"kind": "partition-lanes", "by": "partition"}
    by_element = {n["element"]: n for n in view["nodes"]}
    assert by_element["a"]["data"]["partition"] == "Capa1"
    assert by_element["a"]["data"]["x-capa"] == "uno"
    assert by_element["b"]["data"]["partition"] == "Capa2"
