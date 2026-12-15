"""`style.kinds.<kind>.label`: el texto de leyenda de un kind viaja de la spec y de la paleta
hasta la entrada de kind de la leyenda resuelta, sin ser una propiedad visual."""

from __future__ import annotations

from sldb.views.notations import spec_style_kinds
from sldb.views.notations.legend import legend
from sldb.notations import resolve_style
from sldb.notations.kind_style import KindStyle


def test_spec_style_kinds_keeps_the_label() -> None:
    spec = {"style": {"kinds": {"tabla-app-nueva": {"fill": "#ffffff", "label": "Tabla nueva de la app"}}}}
    assert spec_style_kinds(spec) == {"tabla-app-nueva": {"fill": "#ffffff", "label": "Tabla nueva de la app"}}


def test_a_kind_style_accepts_a_label_and_defaults_to_none() -> None:
    assert KindStyle(shape="rect", icon="box", fill="#fff", stroke="#000", label="Caja").label == "Caja"
    assert KindStyle(shape="rect", icon="box", fill="#fff", stroke="#000").label == ""


def test_the_resolved_legend_carries_the_spec_label_before_the_palette_one() -> None:
    palette = {"colors": {}, "kinds": {"svc": {"fill": "#eeeeee", "label": "Servicio (paleta)"}}}
    spec_kinds = {"svc": {"fill": "#ffffff", "label": "Servicio"}}
    nodes = [{"kind": "svc", "style": resolve_style(None, "svc", spec_kinds, palette)}]
    assert legend([], [], nodes, palette)["kinds"][0]["label"] == "Servicio"
    from_palette = [{"kind": "svc", "style": resolve_style(None, "svc", None, palette)}]
    assert legend([], [], from_palette, palette)["kinds"][0]["label"] == "Servicio (paleta)"


def test_without_a_label_the_legend_entry_has_none() -> None:
    nodes = [{"kind": "svc", "style": resolve_style(None, "svc", {"svc": {"fill": "#ffffff"}}, None)}]
    assert "label" not in legend([], [], nodes, None)["kinds"][0]
