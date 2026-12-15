"""Encodings eje->propiedad, `stroke_style`, anillos con sectores y `DiagramType.rings`."""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml

import sldb.api as api
from sldb.api import resolve_documents, sync_notation, sync_palette
from sldb.views.notations.node_view import node_view
from sldb.views.notations.ring_layout import resolved_layout, ring_assignment
from sldb.views.notations.store_docs import load_docs
from sldb.views.notations import SpecSync, resolve_view
from sldb.notations import DiagramType, NotationSpec


def _base_glyph(**extra):
    return {"ref": "GlyphDoc:demo.base", "payload": {"model": "SpecNodeDoc", "shape": "box", "where": "", **extra}}


ENCODINGS = [
    {"field": "kind", "property": "shape", "map": {"a": "diamond", "b": "circle"}},
    {"field": "tier", "property": "fill", "map": {"x": "#112233", "y": "#445566"}},
]


def test_diagram_type_rings_y_stroke_style_del_glifo():
    assert DiagramType.rings == "rings"
    spec = NotationSpec.model_validate({
        "name": "demo-rings", "diagram_type": "rings",
        "glyphs": [{"id": "base", "model": "SpecNodeDoc", "shape": "circle"}],
    })
    assert spec.glyphs[0].stroke_style == "solid"
    dashed = NotationSpec.model_validate({
        "name": "demo-rings", "diagram_type": "rings",
        "glyphs": [{"id": "base", "model": "SpecNodeDoc", "shape": "circle", "stroke_style": "dashed"}],
    })
    assert dashed.glyphs[0].stroke_style == "dashed"


def test_spec_rechaza_stroke_style_encoding_y_ring_order_invalidos():
    base = {"name": "demo-rings", "diagram_type": "rings",
            "glyphs": [{"id": "base", "model": "SpecNodeDoc", "shape": "circle"}]}
    with pytest.raises(Exception, match="stroke_style"):
        NotationSpec.model_validate({**base, "glyphs": [{**base["glyphs"][0], "stroke_style": "dotted"}]})
    with pytest.raises(Exception, match="property"):
        NotationSpec.model_validate({**base, "encodings": [{"field": "k", "property": "icon", "map": {"a": "cpu"}}]})
    with pytest.raises(Exception, match="shape tokens"):
        NotationSpec.model_validate({**base, "encodings": [{"field": "k", "property": "shape", "map": {"a": "nope"}}]})
    with pytest.raises(Exception, match="repeats"):
        bad = {**base, "layout": {"kind": "graph", "style": "rings", "ring_order": [["0a", "0a"], 1]}}
        NotationSpec.model_validate(bad)


def test_dos_encodings_resuelven_cuatro_estilos_con_un_glifo_base():
    seen = set()
    for kind in ("a", "b"):
        for tier in ("x", "y"):
            node = node_view("SpecNodeDoc:n", {"title": "N", "kind": kind, "data": {"tier": tier}},
                             [_base_glyph()], [], encodings=ENCODINGS)
            seen.add((node["shape"], node["style"]["fill"]["light"], node["style"]["source"]["fill"]))
    assert seen == {
        ("diamond", "#112233", "encoding"), ("diamond", "#445566", "encoding"),
        ("circle", "#112233", "encoding"), ("circle", "#445566", "encoding"),
    }


def test_encoding_con_campo_punteado_busca_dentro_de_data():
    # `extensions.clase` vive en `payload["data"]["extensions"]`: sin buscar la ruta
    # dentro de `data`, ningun encoding punteado (ni el `ring_field`) resolvia nada.
    encodings = [{"field": "extensions.clase", "property": "shape", "map": {"mecanismo": "diamond"}}]
    node = node_view("SpecNodeDoc:n", {"title": "N", "data": {"extensions": {"clase": "mecanismo"}}},
                     [_base_glyph()], [], encodings=encodings)
    assert node["shape"] == "diamond"


def test_el_glifo_explicito_manda_sobre_el_encoding():
    glyph = {"ref": "GlyphDoc:demo.specific", "payload": {
        "model": "SpecNodeDoc", "shape": "cloud", "where": 'kind = "a"', "fill": "#000000"}}
    node = node_view("SpecNodeDoc:n", {"title": "N", "kind": "a", "data": {"tier": "x"}}, [glyph], [], encodings=ENCODINGS)
    assert node["shape"] == "cloud"
    assert node["style"]["fill"] == {"light": "#000000", "dark": "#000000"}
    assert node["style"]["source"]["fill"] == "glyph"


def test_ring_order_con_lista_da_sector_en_el_mismo_anillo():
    layout = {"kind": "graph", "style": "rings", "ring_field": "capa", "ring_order": [["0a", "0b"], 1, 2]}
    assert ring_assignment(layout, "0a") == {"ring": 0, "sector": 0, "value": "0a"}
    assert ring_assignment(layout, "0b") == {"ring": 0, "sector": 1, "value": "0b"}
    assert ring_assignment(layout, 2) == {"ring": 2, "sector": 0, "value": 2}
    resolved = resolved_layout(layout)
    assert resolved["rings"][0] == {
        "ring": 0, "values": ["0a", "0b"],
        "sectors": [{"value": "0a", "sector": 0, "ring": 0}, {"value": "0b", "sector": 1, "ring": 0}],
    }


def _docs(glyph_payload):
    return {
        "NotationDoc:demo-rings": {"model": "NotationDoc", "payload": {
            "id": "demo-rings", "palette": None, "level": "both",
            "layout": {"kind": "graph", "style": "rings", "ring_field": "capa", "ring_order": [["0a", "0b"], 1, 2]},
            "encodings": ENCODINGS, "glyphs": ["GlyphDoc:demo-rings.base"], "links": [], "markers": []}},
        "GlyphDoc:demo-rings.base": {"model": "GlyphDoc", "payload": glyph_payload},
        "SpecNodeDoc:n0a": {"model": "SpecNodeDoc", "payload": {"title": "A", "kind": "a", "data": {"tier": "x", "capa": "0a"}}},
        "SpecNodeDoc:n0b": {"model": "SpecNodeDoc", "payload": {"title": "B", "kind": "b", "data": {"tier": "y", "capa": "0b"}}},
        "SpecNodeDoc:n1": {"model": "SpecNodeDoc", "payload": {"title": "C", "kind": "a", "data": {"tier": "y", "capa": 1}}},
    }


def test_resolve_documents_lleva_stroke_style_anillo_y_sector(tmp_path):
    glyph = {"id": "demo-rings.base", "model": "SpecNodeDoc", "shape": "box", "stroke_style": "dashed"}
    res = resolve_documents(tmp_path, "NotationDoc:demo-rings",
                            ["SpecNodeDoc:n0a", "SpecNodeDoc:n0b", "SpecNodeDoc:n1"],
                            docs=_docs(glyph), relation_refs=[])
    by_doc = {n["doc"]: n for n in res["nodes"]}
    assert by_doc["SpecNodeDoc:n0a"]["stroke_style"] == "dashed"
    assert by_doc["SpecNodeDoc:n0a"]["style"]["stroke_style"] == "dashed"
    assert by_doc["SpecNodeDoc:n0a"]["shape"] == "diamond"
    assert (by_doc["SpecNodeDoc:n0a"]["ring"], by_doc["SpecNodeDoc:n0a"]["sector"]) == (0, 0)
    assert (by_doc["SpecNodeDoc:n0b"]["ring"], by_doc["SpecNodeDoc:n0b"]["sector"]) == (0, 1)
    assert (by_doc["SpecNodeDoc:n1"]["ring"], by_doc["SpecNodeDoc:n1"]["sector"]) == (1, 0)
    assert res["layout"]["rings"][0]["values"] == ["0a", "0b"]
    assert res["legend"]["glyphs"][0]["stroke_style"] == "dashed"
    assert res["legend"]["encodings"] == ENCODINGS


def test_sync_escribe_encodings_y_stroke_style_en_el_store(tmp_path):
    project = tmp_path / "project"
    project.mkdir()
    store = project / ".sldb"
    api.init_store(project)
    sync_palette(store, "default")
    notation = {
        "name": "demo-rings", "diagram_type": "rings",
        "layout": {"kind": "graph", "style": "rings", "ring_field": "capa", "ring_order": [["0a", "0b"], 1, 2]},
        "glyphs": [{"id": "base", "model": "SpecNodeDoc", "shape": "box", "stroke_style": "dashed"}],
        "encodings": ENCODINGS,
    }
    path = project / "notations" / "demo-rings.yml"
    path.parent.mkdir(parents=True)
    path.write_text(yaml.safe_dump(notation), encoding="utf-8")
    sync_notation(store, path)
    docs = load_docs(store, None)
    assert docs["NotationDoc:demo-rings"]["payload"]["encodings"] == ENCODINGS
    assert docs["GlyphDoc:demo-rings.base"]["payload"]["stroke_style"] == "dashed"
    assert docs["NotationDoc:demo-rings"]["payload"]["diagram_type"] == "rings"


def test_un_spec_rings_sincroniza_nodos_y_aristas_y_resuelve(tmp_path):
    # El tipo `rings` ya es `DiagramType`, pero su sync no tenia colecciones: un spec
    # `rings` sincronizaba sin nodos ni aristas (vista vacia) pese a la notacion valida.
    project = tmp_path / "project"
    project.mkdir()
    api.init_store(project)
    notation = {
        "name": "demo-rings", "diagram_type": "rings",
        "layout": {"kind": "graph", "style": "rings", "ring_field": "capa", "ring_order": [["0a", "0b"], 1]},
        "glyphs": [{"id": "base", "model": "SpecNodeDoc", "shape": "box", "label": "{title}"}],
        "links": [{"id": "dep", "relation": "depends_on", "draw": "line", "line": "solid", "target_end": "open-arrow"}],
    }
    notation_path = project / "demo-rings.yml"
    notation_path.write_text(yaml.safe_dump(notation), encoding="utf-8")
    spec = {
        "id": "piezas", "title": "Piezas", "type": "rings", "version": "1",
        "data": {
            "nodes": {
                "a": {"label": "A", "capa": "0a"},
                "b": {"label": "B", "capa": "0b"},
                "c": {"label": "C", "capa": 1},
            },
            "edges": [{"from": "c", "to": "a", "relation": "depends_on"}],
        },
    }
    spec_path = project / "piezas.yml"
    spec_path.write_text(yaml.safe_dump(spec), encoding="utf-8")
    report = SpecSync(project / ".sldb", out_dir=project / "specs").sync(spec_path, notation=notation_path)
    assert report.problems == [], report.problems
    view = resolve_view(project / ".sldb", report.spec_id)
    assert [n["label"] for n in view["nodes"]] == ["A", "B", "C"]
    assert [(n["ring"], n["sector"]) for n in view["nodes"]] == [(0, 0), (0, 1), (1, 0)]
    assert len(view["links"]) == 1 and view["links"][0]["relation"] == "depends_on"
