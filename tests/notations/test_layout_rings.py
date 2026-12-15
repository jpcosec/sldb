"""Layout `rings`: `ring_field` obligatorio y `ring_order` lista de strings sin repetir."""

from __future__ import annotations

import pytest

from sldb.notations.notation_spec import NotationSpec

_GLYPH = {"id": "box", "title": "Box", "model": "SpecNodeDoc", "shape": "class-box", "label": "{title}"}


def _spec(layout: dict) -> NotationSpec:
    return NotationSpec(name="rings-n", diagram_type="class", layout=layout, glyphs=[_GLYPH])


def test_rings_with_ring_field_is_accepted():
    layout = {"kind": "graph", "style": "rings", "ring_field": "status"}
    assert _spec(layout).layout == layout


def test_rings_with_ring_order_list_of_strings_is_accepted():
    layout = {"kind": "graph", "style": "rings", "ring_field": "status", "ring_order": ["open", "closed"]}
    assert _spec(layout).layout == layout


@pytest.mark.parametrize("layout", [{"kind": "graph", "style": "rings"}, {"kind": "graph", "style": "rings", "ring_field": "  "}, {"kind": "graph", "style": "rings", "ring_field": 3}])
def test_rings_without_ring_field_is_rejected(layout):
    with pytest.raises(ValueError, match="layout.ring_field is required"):
        _spec(layout)


@pytest.mark.parametrize("order", ["open,closed", ["open", "open"], ["open", 3], None])
def test_rings_with_invalid_ring_order_is_rejected(order):
    with pytest.raises(ValueError, match="layout.ring_order must be a list of strings without repeats"):
        _spec({"kind": "graph", "style": "rings", "ring_field": "status", "ring_order": order})
