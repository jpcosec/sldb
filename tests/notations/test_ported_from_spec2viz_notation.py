"""Portado de spec2viz tests/test_notation.py: gramatica del YAML de notacion, builtins y su
sincronizacion al store, contra `sldb.notations` y `sldb.api.notations`.

Casos no portados (o portados en parte), con su motivo:
- test_cli_list_and_validate, parte `notation validate`: sldb no tiene un comando
  `sldb notations validate` (es el primer pedido de la nota de inbox
  20261115-192054, otra tarea). La parte `notation list` se porta contra `sldb notations list`,
  que imprime JSON en vez de lineas `nombre: tipo`.
- test_cli_notation_sync, parte `--strict` y salida de texto "Synced notation ...":
  `sldb notations sync --notation` imprime el SyncReport en JSON y no tiene `--strict` para
  notaciones; se porta comprobando el JSON (glifos, links y creados de la sintetica).
"""
import json

import pytest
import yaml

import sldb.api as sldb_api
from sldb.api.notations import NotationSync
from sldb.cli import main
from sldb.notations import DiagramType, NotationSpec, load_notation
from tests.notations.synthetic_notations import write_all, write_notation
from sldb.notations.exceptions import ValidationError

MINIMAL = {
    "name": "mini",
    "diagram_type": "class",
    "glyphs": [{"id": "box", "model": "SpecNodeDoc", "shape": "class-box"}],
    "links": [{"id": "inh", "relation": "inheritance", "target_end": "hollow-triangle"}],
}


def _with(**changes) -> dict:
    raw = yaml.safe_load(yaml.safe_dump(MINIMAL))
    raw.update(changes)
    return raw


# --- gramatica ------------------------------------------------------------------------

def test_synthetic_notations_load_and_cover_every_diagram_type(tmp_path):
    specs = [load_notation(path) for path in write_all(tmp_path).values()]
    assert {s.diagram_type for s in specs} == {t.value for t in DiagramType}
    for spec in specs:
        assert spec.glyphs


def test_wildcard_link_and_free_relations():
    spec = NotationSpec.model_validate(_with(diagram_type="component", links=[{"id": "any", "relation": "*"}, {"id": "c", "relation": "contains", "draw": "nest"}]))
    assert spec.relations == ["contains"]
    with pytest.raises(Exception, match="never emits"):
        NotationSpec.model_validate(_with(links=[{"id": "l", "relation": "uses"}]))
    with pytest.raises(Exception, match="vocabulary token"):
        NotationSpec.model_validate(_with(links=[{"id": "l", "relation": "Uses It"}]))


def test_demo_class_notation_matches_the_class_spec_vocabulary(tmp_path):
    spec = load_notation(write_notation(tmp_path, "demo-class"))
    assert spec.relations == ["contains", "inheritance", "realization", "composition", "association", "aggregation", "dependency"]
    assert [g.id for g in spec.glyphs][-1] == "thing" and spec.glyphs[-1].where == ""
    assert spec.glyphs[0].id == "package" and spec.glyphs[0].shape == "package" and spec.glyphs[0].where == 'collection = "packages"'
    assert spec.glyphs[1].where == 'kind = "interface"' and spec.glyphs[1].keyword == "«interface»"
    assert {l.id: l.draw for l in spec.links}["contains"] == "nest"
    assert {l.id: (l.draw, l.line, l.source_end, l.target_end) for l in spec.links}["composition"] == ("line", "solid", "filled-diamond", "none")


def test_demo_state_nests_contains_and_marks_the_initial_state(tmp_path):
    spec = load_notation(write_notation(tmp_path, "demo-state"))
    links = {l.relation: l for l in spec.links}
    assert links["contains"].draw == "nest" and links["transitions_to"].draw == "line"
    assert spec.markers[0].model_dump() == {"id": "initial", "shape": "filled-circle", "model": "SpecNodeDoc", "where": "has(initial)"}
    assert spec.glyphs[0].where == "nonempty(contains)"


def test_minimal_notation_defaults():
    spec = NotationSpec.model_validate(MINIMAL)
    assert spec.level == "types" and spec.layout == {"kind": "graph"} and spec.projection == "all"
    assert spec.links[0].draw == "line" and spec.links[0].line == "solid" and spec.links[0].source_end == "none"
    assert spec.models == ["SpecNodeDoc"] and spec.relations == ["inheritance"]


@pytest.mark.parametrize(
    "changes, message",
    [
        ({"name": "Mini Notation"}, "notation name"),
        ({"diagram_type": "mindmap"}, "diagram type"),
        ({"level": "all"}, "level"),
        ({"layout": {"kind": "force"}}, "layout.kind"),
        ({"layout": {"kind": "graph", "direction": "UP"}}, "layout.direction"),
        ({"glyphs": []}, "glyphs"),
        ({"glyphs": [{"id": "a", "model": "SpecNodeDoc", "shape": "x", "where": 'kind = "a"'}]}, "no default glyph"),
        ({"glyphs": [{"id": "a", "model": "SpecNodeDoc", "shape": "x"}, {"id": "a", "model": "SpecNodeDoc", "shape": "y"}]}, "more than once"),
        ({"glyphs": [{"id": "a", "model": "SpecNodeDoc", "shape": "x", "where": "kind = = 1"}]}, "does not parse"),
        ({"links": [{"id": "l", "relation": "uses"}]}, "never emits"),
        ({"links": [{"id": "l", "relation": "inheritance", "draw": "curve"}]}, "draw"),
        ({"links": [{"id": "l", "relation": "inheritance", "target_end": "spear"}]}, "terminal"),
        ({"links": [{"id": "l", "relation": "inheritance", "model": "AssocDoc"}]}, "declares no ends"),
        ({"links": [{"id": "l", "relation": "inheritance"}, {"id": "m", "relation": "inheritance"}]}, "more than one link"),
        ({"glyphs": [{"id": "a", "model": "SpecNodeDoc", "shape": "x", "colour": "red"}]}, "colour"),
    ],
)
def test_invalid_notations_are_rejected(changes, message):
    # el mensaje de `diagram_type` en spec2viz era "not a spec2viz diagram type"; aqui solo se
    # exige "diagram type" (el nombre del paquete no es contrato). El parser de `where` lo conecta
    # el import de sldb.api.notations de arriba.
    with pytest.raises(Exception) as excinfo:
        NotationSpec.model_validate(_with(**changes))
    assert message in str(excinfo.value)


def test_free_relation_diagram_types_accept_any_relation():
    spec = NotationSpec.model_validate(_with(diagram_type="component", links=[{"id": "l", "relation": "loads_path"}]))
    assert spec.relations == ["loads_path"]


def test_load_notation_from_path_and_unknown_name(tmp_path):
    path = tmp_path / "mine.yml"
    path.write_text(yaml.safe_dump(MINIMAL), encoding="utf-8")
    assert load_notation(path).name == "mini"
    with pytest.raises(ValidationError, match="unknown notation"):
        load_notation("nope")
    path.write_text("- not\n- a mapping\n", encoding="utf-8")
    with pytest.raises(ValidationError, match="a mapping"):
        load_notation(path)


# --- CLI sin store ----------------------------------------------------------------------

def test_cli_list(tmp_path, capsys):
    """Parte `list` de test_cli_list_and_validate (ver docstring del modulo)."""
    sldb_api.init_store(tmp_path)
    assert main(["notations", "list", "--store", str(tmp_path / ".sldb")]) == 0
    listing = json.loads(capsys.readouterr().out)
    assert "builtin_notations" not in listing and listing["store_notations"] == []
    assert "default" in listing["builtin_palettes"]


# --- contra un store real ---------------------------------------------------------------

@pytest.fixture
def store(tmp_path):
    sldb_api.init_store(tmp_path)
    return tmp_path / ".sldb"


def test_notation_sync_writes_docs_and_edges(store, tmp_path):
    report = NotationSync(store).sync(write_notation(tmp_path, "demo-state"))
    assert sorted(report.created) == [
        "GlyphDoc:demo-state.composite", "GlyphDoc:demo-state.state",
        "LinkDoc:demo-state.substate", "LinkDoc:demo-state.transition",
        "NotationDoc:demo-state",
    ]
    assert report.relation_types_added == ["transitions_to"]  # `contains` es builtin
    assert report.unresolved == [] and report.edge_errors == []
    root = store.parent
    assert (root / "sldb" / "notations" / "demo-state" / "notation.md").exists()
    assert (root / "sldb" / "notations" / "demo-state" / "glyphs" / "composite.md").exists()
    assert (root / "sldb" / "notations" / "demo-state" / "links" / "transition.md").exists()

    notation = yaml.safe_load((root / "sldb" / "notations" / "demo-state" / "notation.md").read_text(encoding="utf-8").split("---")[1])
    assert notation["layout"] == {"kind": "graph", "direction": "LR"} and notation["markers"][0]["where"] == "has(initial)"
    assert notation["glyphs"] == ["GlyphDoc:demo-state.composite", "GlyphDoc:demo-state.state"]

    rels = sorted((r.relation, r.target) for r in sldb_api.edges_from(store, "NotationDoc:demo-state") if r.relation == "references")
    assert ("references", "sldb://document/GlyphDoc:demo-state.state") in rels
    assert ("references", "sldb://document/LinkDoc:demo-state.transition") in rels
    link_rels = {(r.relation, r.target) for r in sldb_api.edges_from(store, "LinkDoc:demo-state.transition")}
    assert ("references", "sldb://relation_type/transitions_to") in link_rels
    assert ("references", "sldb://document/NotationDoc:demo-state") in link_rels


def test_notation_sync_is_idempotent_and_prunes(store, tmp_path):
    sync = NotationSync(store)
    path = tmp_path / "mini.yml"
    path.write_text(yaml.safe_dump(MINIMAL), encoding="utf-8")
    first = sync.sync(path)
    again = sync.sync(path)
    assert first.created and again.created == [] and len(again.updated) == 3 and again.deleted == []

    smaller = yaml.safe_load(yaml.safe_dump(MINIMAL))
    smaller["links"] = []
    path.write_text(yaml.safe_dump(smaller), encoding="utf-8")
    pruned = sync.sync(path)
    assert pruned.deleted == ["LinkDoc:mini.inh"] and not sldb_api.doc_exists(store, "LinkDoc/mini.inh")


def test_notation_naming_an_unregistered_model_is_reported(store, tmp_path):
    path = tmp_path / "other.yml"
    path.write_text(yaml.safe_dump(_with(name="other", glyphs=[{"id": "b", "model": "ClassDoc", "shape": "box"}])), encoding="utf-8")
    report = NotationSync(store).sync(path)
    assert report.unresolved == ["notation other: model 'ClassDoc' is not registered in the store"]


def test_cli_notation_sync(store, tmp_path, capsys):
    assert main(["notations", "sync", "--notation", str(write_notation(tmp_path, "demo-class")), "--store", str(store)]) == 0
    report = json.loads(capsys.readouterr().out)
    created = report["created"]
    assert sum(c.startswith("GlyphDoc:demo-class.") for c in created) == 4
    assert sum(c.startswith("LinkDoc:demo-class.") for c in created) == 7
    assert len(created) == 12 and report["unresolved"] == [] and report["edge_errors"] == []
    # la CLI de sldb sale con SystemExit(mensaje) en vez de exit 1 + texto
    with pytest.raises(SystemExit, match="unknown notation"):
        main(["notations", "sync", "--notation", "nope", "--store", str(store)])


def test_wildcard_link_leaves_no_dangling_relation_type(store, tmp_path):
    report = NotationSync(store).sync(write_notation(tmp_path, "demo-component"))
    assert report.unresolved == [] and report.edge_errors == []
    link = yaml.safe_load((store.parent / "sldb" / "notations" / "demo-component" / "links" / "relation.md").read_text(encoding="utf-8").split("---")[1])
    assert link["relation"] == "*" and link["relation_type"] == ""
    targets = {r.target for r in sldb_api.edges_from(store, "LinkDoc:demo-component.relation") if r.relation == "references"}
    assert targets == {"sldb://document/NotationDoc:demo-component"}
