"""`SpecSync`: el spec como namespace sobre el store sldb (SpecDoc, SpecNodeDoc, RelationDoc).

Portado de spec2viz `tests/test_sldb_sync.py` con el minimo cambio: imports de
`sldb.api.notations`, la CLI click `spec2viz diagram sync` pasa a `sldb notations sync --spec`,
el spec invalido se valida con `validate=load_spec` (el cargador de sldb, D3), el desajuste de
notacion es `NotationMismatchError` de sldb y la parte de `SldbAtomResolver.edges_of` (superficie
de spec2viz, no migrada) se comprueba con `edges_to` de sldb.
"""
from pathlib import Path

import pytest
import yaml

import sldb.api as sldb_api
from sldb.api.notations import SpecSync, catalog_entries, edge_name, find_store, load_spec, relation_token, resolve_view, spec_edges, spec_elements, to_slash_ref
from sldb.cli import main
from sldb.notations.exceptions import NotationMismatchError
from tests.notations.synthetic_notations import write_notation

ARQ = {
    "id": "arq", "title": "Arq", "type": "component", "version": "1.0", "metadata": {"description": "demo"},
    "data": {
        "nodes": {
            "cli": {"label": "CLI", "kind": "entry", "contains": ["core"]},
            "core": {"label": "Core"},
            "renderers": {"label": "Renderer Dispatch", "atoms": ["atom-nope"]},
        },
        "edges": [
            {"from": "cli", "to": "core", "relation": "uses"},
            {"from": "core", "to": "renderers", "relation": "loads(path)", "label": "x"},
        ],
    },
}
FLOW = {
    "id": "flow", "title": "Flow", "type": "state", "version": "1.0",
    "data": {
        "entity": "Job", "initial": "a",
        "states": [{"id": "a", "label": "A", "refs": ["SpecNodeDoc:arq.core"]}, {"id": "b", "label": "B"}],
        "transitions": [{"from": "a", "to": "b", "on": "go"}],
    },
}


@pytest.fixture
def project(tmp_path):
    sldb_api.init_store(tmp_path)
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "arq.yml").write_text(yaml.safe_dump(ARQ), encoding="utf-8")
    (tmp_path / "docs" / "flow.yml").write_text(yaml.safe_dump(FLOW), encoding="utf-8")
    write_notation(tmp_path / "docs" / "notations", "demo-component")
    write_notation(tmp_path / "docs" / "notations", "demo-state")
    write_notation(tmp_path / "docs" / "notations", "demo-class")
    return tmp_path


def _notation(project, name):
    return project / "docs" / "notations" / f"{name}.yml"


def _rels(records, attr):
    return sorted((r.relation, getattr(r, attr).removeprefix("sldb://document/")) for r in records
                  if r.relation in ("uses", "loads_path", "transitions_to", "references", "contains"))


# --- puro ---------------------------------------------------------------------------

def test_pure_extraction_and_tokens():
    assert [e["id"] for e in spec_elements(ARQ)] == ["cli", "core", "renderers"]
    assert spec_elements(ARQ)[0]["contains"] == ["core"] and spec_elements(ARQ)[2]["atoms"] == ["atom-nope"]
    assert spec_edges(ARQ) == [
        {"from": "cli", "to": "core", "relation": "uses", "label": "", "condition": "", "attributes": {}},
        {"from": "core", "to": "renderers", "relation": "loads_path", "label": "x", "condition": "", "attributes": {}},
    ]
    assert spec_edges(FLOW) == [{"from": "a", "to": "b", "relation": "transitions_to", "label": "go", "condition": "", "attributes": {"event": "go", "on": "go"}}]
    assert edge_name("arq", 1, 2, spec_edges(ARQ)[0]) == "arq.01-cli__uses__core" and edge_name("x", 7, 123, {"from": "a", "relation": "r", "to": "b"}) == "x.007-a__r__b"
    assert relation_token(" Depends-On ", "x") == "depends_on" and relation_token("", "uses") == "uses"


def test_state_scxml_fields_reach_the_resolved_view():
    # estados: parallel/initial/final+donedata/history/onentry/onexit y x-* viajan en `data`,
    # refs/atoms en sus listas; transiciones: todo eso (internal, sin evento incluida) en attributes
    spec = {"type": "state", "data": {"entity": "Job", "initial": "p", "states": [
        {"id": "p", "label": "P", "parallel": True, "contains": ["r1"], "x-origen": "test",
         "refs": ["SpecDoc:flow"], "atoms": ["atom-p"]},
        {"id": "r1", "label": "R1", "initial": "a", "contains": ["a", "h"], "onentry": ["enter()"], "onexit": ["exit()"]},
        {"id": "a", "label": "A"},
        {"id": "h", "label": "H", "history": "deep"},
        {"id": "done", "label": "Done", "final": True, "donedata": {"outcome": "ready"}},
    ], "transitions": [
        {"from": "r1", "to": "h", "type": "internal", "refs": ["SpecDoc:flow"], "atoms": ["atom-t"],
         "trigger_type": "timer", "decider": "rule", "x-peso": "3"},
        {"from": "p", "to": "done", "guard": "both done"},
    ]}}
    els = {e["id"]: e for e in spec_elements(spec)}
    assert els["p"]["contains"] == ["r1"] and els["p"]["data"]["parallel"] is True and els["p"]["data"]["x-origen"] == "test"
    assert els["p"]["refs"] == ["SpecDoc:flow"] and els["p"]["atoms"] == ["atom-p"]
    assert els["r1"]["data"]["initial"] == "a" and els["r1"]["data"]["onentry"] == ["enter()"] and els["r1"]["data"]["onexit"] == ["exit()"]
    assert els["h"]["data"]["history"] == "deep"
    assert els["done"]["data"] == {"final": True, "donedata": {"outcome": "ready"}}
    internal, eventless = spec_edges(spec)
    assert internal["to"] == "h" and internal["attributes"] == {
        "type": "internal", "trigger_type": "timer", "decider": "rule",
        "refs": ["SpecDoc:flow"], "atoms": ["atom-t"], "x-peso": "3"}
    assert eventless["to"] == "done" and eventless["attributes"] == {"cond": "both done", "guard": "both done"}  # sin evento: sin event


def test_state_event_cond_and_on_guard_give_the_same_resolved_view():
    # sintetica: `event`/`cond` (SCXML) y `on`/`guard` (alias heredados) resuelven igual
    base = {"entity": "Job", "initial": "a", "states": [{"id": "a", "label": "A"}, {"id": "b", "label": "B"}]}
    scxml = {"type": "state", "data": {**base, "transitions": [
        {"from": "a", "to": "b", "event": "go", "cond": "x > 1"}]}}
    alias = {"type": "state", "data": {**base, "transitions": [
        {"from": "a", "to": "b", "on": "go", "guard": "x > 1"}]}}
    assert spec_edges(scxml) == spec_edges(alias)
    (edge,) = spec_edges(scxml)
    assert edge["attributes"] == {"event": "go", "cond": "x > 1", "on": "go", "guard": "x > 1"} and edge["label"] == "go [x > 1]"


def test_state_cond_and_sequence_guard_land_in_their_own_fields():
    state = {"type": "state", "data": {"states": [], "transitions": [
        {"from": "a", "to": "b", "on": "go", "guard": "x > 1"}]}}
    sequence = {"type": "sequence", "data": {"participants": [], "messages": [
        {"from": "a", "to": "b", "message": "hi", "condition": "x > 1"}]}}
    (state_edge,) = spec_edges(state)
    (sequence_edge,) = spec_edges(sequence)
    # en state la guarda viaja con el nombre SCXML `cond` (y el evento en `event`); en sequence sigue en `guard`
    assert state_edge["attributes"]["cond"] == sequence_edge["attributes"]["guard"] == "x > 1"
    assert state_edge["attributes"]["event"] == "go"
    # transición: la vista entrega también los nombres de antes hasta que los consumidores lean event/cond
    assert state_edge["attributes"]["on"] == "go" and state_edge["attributes"]["guard"] == "x > 1"
    assert state_edge["condition"] == sequence_edge["condition"] == ""
    assert "condition" not in state_edge["attributes"] and "condition" not in sequence_edge["attributes"]
    assert to_slash_ref("AtomDoc:atom-a") == "AtomDoc/atom-a" and to_slash_ref("desk:TaskDoc:t") == "desk:TaskDoc/t"


# --- contra un store real -----------------------------------------------------------

def test_sync_writes_spec_nodes_and_edges(project):
    store = project / ".sldb"
    report = SpecSync(store).sync(project / "docs" / "arq.yml", notation=_notation(project, "demo-component"))

    assert sorted(report.created) == sorted([
        "SpecDoc:arq", "SpecNodeDoc:arq.cli", "SpecNodeDoc:arq.core", "SpecNodeDoc:arq.renderers",
        "RelationDoc:arq.01-cli__uses__core", "RelationDoc:arq.02-core__loads_path__renderers",
        "NotationDoc:demo-component", "GlyphDoc:demo-component.boundary", "GlyphDoc:demo-component.entry", "GlyphDoc:demo-component.node",
        "LinkDoc:demo-component.contains", "LinkDoc:demo-component.relation",
    ])
    assert report.relation_types_added == ["loads_path", "uses"]
    assert report.unresolved == ["arq.renderers: 'AtomDoc:atom-nope' no existe en el store"]
    assert report.edge_errors == []

    out = project / "docs" / "sldb" / "arq"
    assert (out / "arq.md").exists() and (out / "nodes" / "arq.cli.md").exists() and (out / "edges" / "arq.01-cli__uses__core.md").exists()
    assert (project / "sldb" / "relation_types" / "loads_path.md").exists()
    assert sldb_api.doc_exists(store, "SpecNodeDoc/arq.renderers") and sldb_api.doc_exists(store, "RelationTypeDoc/reltype-uses")

    node = yaml.safe_load((out / "nodes" / "arq.cli.md").read_text(encoding="utf-8").split("---")[1])
    node.pop("sldb", None)  # sldb_api stamps generated provenance metadata on create_document
    assert node == {"id": "arq.cli", "spec": "SpecDoc:arq", "element": "cli", "kind": "entry", "collection": "nodes", "refs": [], "atom_refs": [], "contains": ["SpecNodeDoc:arq.core"], "data": {}}
    spec_doc = yaml.safe_load((out / "arq.md").read_text(encoding="utf-8").split("---")[1])
    assert spec_doc["spec_path"] == "docs/arq.yml" and len(spec_doc["sha256"]) == 64
    assert spec_doc["notation"] == "NotationDoc:demo-component" and spec_doc["category"] == ""
    assert spec_doc["nodes"] == ["SpecNodeDoc:arq.cli", "SpecNodeDoc:arq.core", "SpecNodeDoc:arq.renderers"]

    assert _rels(sldb_api.edges_from(store, "SpecNodeDoc:arq.cli"), "target") == [
        ("contains", "SpecNodeDoc:arq.core"), ("references", "SpecDoc:arq"), ("uses", "SpecNodeDoc:arq.core"),
    ]
    assert ("loads_path", "SpecNodeDoc:arq.renderers") in _rels(sldb_api.edges_from(store, "SpecNodeDoc:arq.core"), "target")


def test_sync_preserves_non_element_data_in_spec_doc(project):
    SpecSync(project / ".sldb").sync(project / "docs" / "flow.yml", notation=_notation(project, "demo-state"))
    flow_doc = yaml.safe_load((project / "docs" / "sldb" / "flow" / "flow.md").read_text(encoding="utf-8").split("---")[1])
    # `entity` (y el resto de claves que no son elementos ni aristas) se conserva; `states` y
    # `transitions` ya viajan como nodos y aristas, asi que no se duplican en `data`.
    assert flow_doc["data"] == {"entity": "Job", "initial": "a"}
    docs = {f"{d.model_name}:{d.name}": d.payload for d in sldb_api.load_runtime_documents(project / ".sldb", None, include_linked=False)}
    assert docs["SpecDoc:flow"]["data"] == {"entity": "Job", "initial": "a"}


def test_resolve_view_carries_the_spec_doc_style(project):
    styled = yaml.safe_load(yaml.safe_dump(FLOW))
    styled["style"] = {"kinds": {"processing": {"fill": "#ffeecc"}}}
    (project / "docs" / "styled.yml").write_text(yaml.safe_dump(styled), encoding="utf-8")
    SpecSync(project / ".sldb").sync(project / "docs" / "styled.yml", notation=_notation(project, "demo-state"))
    assert resolve_view(project / ".sldb", "SpecDoc:flow")["style"] == {"processing": {"fill": "#ffeecc"}}


def test_refs_across_specs_show_up_as_edges_the_catalog_reads(project):
    store = project / ".sldb"
    sync = SpecSync(store)
    sync.sync(project / "docs" / "arq.yml", notation=_notation(project, "demo-component"))
    report = sync.sync(project / "docs" / "flow.yml", notation=_notation(project, "demo-state"))
    assert report.unresolved == [] and report.edge_errors == []
    assert report.notation == "NotationDoc:demo-state" and "NotationDoc:demo-state" in report.created
    assert "GlyphDoc:demo-state.state" in report.created and "LinkDoc:demo-state.transition" in report.created
    flow_doc = yaml.safe_load((project / "docs" / "sldb" / "flow" / "flow.md").read_text(encoding="utf-8").split("---")[1])
    assert flow_doc["notation"] == "NotationDoc:demo-state"
    assert ("references", "NotationDoc:demo-state") in _rels(sldb_api.edges_from(store, "SpecDoc:flow"), "target")
    state_a = yaml.safe_load((project / "docs" / "sldb" / "flow" / "nodes" / "flow.a.md").read_text(encoding="utf-8").split("---")[1])
    assert state_a["data"] == {"initial": True}
    transition = (project / "docs" / "sldb" / "flow" / "edges" / "flow.01-a__transitions_to__b.md").read_text(encoding="utf-8")
    assert "go" in transition  # el evento viaja en `notes` del RelationDoc

    assert ("references", "SpecNodeDoc:flow.a") in _rels(sldb_api.edges_to(store, "SpecNodeDoc:arq.core"), "source")
    incoming = [(str(r.relation), str(r.source)) for r in sldb_api.edges_to(store, "SpecNodeDoc:arq.core")]
    assert ("references", "sldb://document/SpecNodeDoc:flow.a") in incoming


def test_resync_is_idempotent_and_deletes_what_left_the_spec(project):
    store = project / ".sldb"
    sync = SpecSync(store)
    sync.sync(project / "docs" / "arq.yml", notation=_notation(project, "demo-component"))
    again = sync.sync(project / "docs" / "arq.yml", notation=_notation(project, "demo-component"))
    assert again.created == [] and len(again.updated) == 12 and again.deleted == [] and again.relation_types_added == []

    smaller = yaml.safe_load(yaml.safe_dump(ARQ))
    smaller["data"]["nodes"].pop("renderers")
    smaller["data"]["edges"].pop()
    (project / "docs" / "arq.yml").write_text(yaml.safe_dump(smaller), encoding="utf-8")
    report = SpecSync(store).sync(project / "docs" / "arq.yml", notation=_notation(project, "demo-component"))
    assert sorted(report.deleted) == ["RelationDoc:arq.02-core__loads_path__renderers", "SpecNodeDoc:arq.renderers"]
    assert not sldb_api.doc_exists(store, "SpecNodeDoc/arq.renderers")
    assert not (project / "docs" / "sldb" / "arq" / "nodes" / "arq.renderers.md").exists()
    assert report.edge_errors == [] and report.unresolved == []


def test_invalid_spec_touches_nothing(project):
    (project / "docs" / "bad.yml").write_text("id: bad\ntitle: Bad\ntype: component\nversion: '1'\n", encoding="utf-8")
    with pytest.raises(Exception):
        SpecSync(project / ".sldb", validate=load_spec).sync(project / "docs" / "bad.yml")
    assert not (project / "docs" / "sldb").exists()


def test_find_store_walks_up(project):
    assert find_store(project / "docs") == (project / ".sldb").resolve()


def test_notation_override_and_mismatch(project):
    store = project / ".sldb"
    sync = SpecSync(store)
    report = sync.sync(project / "docs" / "flow.yml", notation="none")
    assert report.notation == "" and not any(d.startswith("NotationDoc") for d in report.created)
    with pytest.raises(NotationMismatchError, match="draws `class` specs"):
        sync.sync(project / "docs" / "flow.yml", notation=_notation(project, "demo-class"))


def test_other_diagram_types_extract_their_own_edges():
    activity = {"type": "activity", "data": {"start": "a", "end": "z", "steps": {
        "a": {"label": "A", "next": "d"}, "d": {"label": "D?", "kind": "decision", "branches": {"yes": "z", "no": "a"}}, "z": {"label": "Z"}}}}
    els = {e["id"]: e for e in spec_elements(activity)}
    # los pasos de start y end conservan su forma; los pseudonodos inicial y final son propios
    assert els["a"]["data"] == {"next": "d"} and els["z"]["data"] == {} and els["d"]["collection"] == "steps" and "branches" in els["d"]["data"]
    assert els["__initial"]["data"] == {"initial": True} and els["__final"]["data"] == {"final": True}
    assert [(e["from"], e["to"], e["relation"], e["label"]) for e in spec_edges(activity)] == [
        ("__initial", "a", "next", ""), ("a", "d", "next", ""), ("d", "z", "branch", "yes"), ("d", "a", "branch", "no"), ("z", "__final", "next", "")]

    sequence = {"type": "sequence", "data": {"participants": [{"id": "u", "kind": "actor"}, {"id": "s"}], "messages": [
        {"from": "u", "to": "s", "message": "hi"}, {"from": "s", "to": "u", "message": "ok", "kind": "return", "condition": "if alive"}, {"from": "u", "to": "s", "message": "bye", "kind": "async"}]}}
    assert [(e["relation"], e["label"], e["condition"], e["attributes"].get("guard")) for e in spec_edges(sequence)] == [("sends", "hi", "", None), ("returns", "ok", "", "if alive"), ("sends_async", "bye", "", None)]
    assert spec_edges(sequence)[1]["attributes"] == {"kind": "return", "message": "ok", "guard": "if alive"}

    matrix = {"type": "component_view_matrix", "data": {
        "views": [{"id": "v", "label": "View", "stages": [{"id": "s1", "label": "One"}, {"id": "s2", "label": "Two"}]}],
        "components": [{"name": "Root", "kind": "core", "stages": {"v": ["s1", "s2"]}, "children": [{"name": "Kid", "kind": "boundary", "stages": {"v": ["s2"]}}]}]}}
    els = {e["id"]: e for e in spec_elements(matrix)}
    assert els["v__s1"]["collection"] == "stages" and els["v__s1"]["data"] == {"view": "v", "view_label": "View", "order": 1}
    assert els["Root"]["contains"] == ["Kid"] and els["Kid"]["kind"] == "boundary" and els["Root"]["data"]["stages"] == {"v": ["s1", "s2"]}
    assert [(e["from"], e["to"], e["relation"]) for e in spec_edges(matrix)] == [("Root", "v__s1", "occupies"), ("Root", "v__s2", "occupies"), ("Kid", "v__s2", "occupies")]

    reflection = {"type": "reflection", "data": {"nodes": {"a": {"label": "A", "kind": "internal"}}, "edges": [{"from": "a", "to": "a", "relation": "uses"}]}}
    assert spec_elements(reflection)[0]["collection"] == "nodes" and spec_edges(reflection)[0]["relation"] == "uses"


def test_catalog_entries_read_vistas(tmp_path):
    (tmp_path / "specs").mkdir()
    (tmp_path / "specs" / "a.yml").write_text("id: a\n", encoding="utf-8")
    (tmp_path / "vistas.yml").write_text(yaml.safe_dump({"vistas": [
        {"id": "va", "category": "Cat", "nav": "A", "desc": "About a", "specs": ["specs/a.yml"]},
        {"id": "vb", "category": "Cat", "title": "B", "specs": []},
    ]}), encoding="utf-8")
    entries = catalog_entries(tmp_path / "vistas.yml")
    assert entries == [{"spec": (tmp_path / "specs" / "a.yml").resolve(), "vista": "va", "notation": None, "src": None, "src_error": None, "errors": [], "catalog": {"category": "Cat", "nav": "A", "summary": "About a"}}]


def test_spec_elements_keep_the_rest_of_the_element_in_data():
    spec = {"type": "class", "data": {"classes": {"a": {"label": "A", "kind": "interface", "attributes": [{"name": "x", "type": "int"}], "methods": []}}}}
    (el,) = spec_elements(spec)
    assert el["kind"] == "interface" and el["data"] == {"attributes": [{"name": "x", "type": "int"}], "methods": []}
    guarded = {"type": "state", "data": {"initial": "a", "states": [{"id": "a", "label": "A"}], "transitions": [{"from": "a", "to": "a", "on": "tick", "guard": "x > 1"}]}}
    assert spec_elements(guarded)[0]["data"] == {"initial": True}
    assert spec_edges(guarded)[0]["label"] == "tick [x > 1]"
    acted = {"type": "state", "data": {"initial": "a", "states": [{"id": "a", "label": "A"}], "transitions": [{"from": "a", "to": "a", "on": "tick", "action": "log()"}]}}
    assert spec_edges(acted)[0]["label"] == "tick / log()" and spec_edges(acted)[0]["attributes"] == {"event": "tick", "on": "tick", "action": "log()"}
    classes = {"type": "class", "data": {"classes": {"A": {}, "B": {}}, "relations": [{"from": "A", "to": "B", "relation": "composition", "from_multiplicity": "1", "to_multiplicity": "0..*", "label": "parts"}]}}
    assert spec_edges(classes)[0]["attributes"] == {"from_multiplicity": "1", "to_multiplicity": "0..*", "label": "parts"}


# --- CLI ----------------------------------------------------------------------------

def test_cli_sync_discovers_store_and_strict_fails_on_unresolved(project, capsys):
    rc = main(["notations", "sync", "--spec", str(project / "docs" / "arq.yml"), "--notation", str(_notation(project, "demo-component"))])
    output = capsys.readouterr().out
    assert rc == 0, output
    assert "Synced arq: 3 nodes, 2 edges (12 created" in output and "atom-nope" in output

    rc = main(["notations", "sync", "--spec", str(project / "docs" / "arq.yml"), "--notation", str(_notation(project, "demo-component")), "--strict"])
    assert rc == 1

    rc = main(["notations", "sync", "--spec", str(project / "docs" / "flow.yml"), "--store", str(project / ".sldb"), "--notation", str(_notation(project, "demo-state")), "--strict"])
    assert rc == 0, capsys.readouterr()


def test_cli_sync_without_store(tmp_path, capsys):
    (tmp_path / "arq.yml").write_text(yaml.safe_dump(ARQ), encoding="utf-8")
    rc = main(["notations", "sync", "--spec", str(tmp_path / "arq.yml")])
    assert rc == 1 and "no `.sldb` store" in capsys.readouterr().err


def test_activity_terminal_end_that_is_not_a_step_is_materialized():
    """`end: end` (como en examples/activity) nombra un nodo terminal: las aristas `next: end` tienen destino."""
    spec = {"id": "activity.t", "type": "activity", "data": {"start": "a", "end": "end", "steps": {
        "a": {"label": "A", "next": "b"}, "b": {"label": "B", "next": "end"}}}}
    elements = {e["id"]: e for e in spec_elements(spec)}
    assert elements["end"]["kind"] == "end" and elements["end"]["data"]["final"] is True and elements["end"]["collection"] == "steps"
    assert "initial" not in elements["a"]["data"] and elements["__initial"]["data"]["initial"] is True and "__final" not in elements
    assert {e["to"] for e in spec_edges(spec)} <= set(elements) and {e["from"] for e in spec_edges(spec)} <= set(elements)


def test_activity_loop_without_start_or_end_has_no_initial_or_final():
    """Un lazo sin `start` ni `end`: sin pseudonodos initial/final ni marcas en los pasos."""
    spec = {"id": "activity.loop", "type": "activity", "data": {"steps": {
        "a": {"label": "A", "next": "b"}, "b": {"label": "B", "next": "a"}}}}
    elements = {e["id"]: e for e in spec_elements(spec)}
    assert set(elements) == {"a", "b"}
    assert all("initial" not in e["data"] and "final" not in e["data"] for e in elements.values())
    assert [(e["from"], e["to"]) for e in spec_edges(spec)] == [("a", "b"), ("b", "a")]


def test_activity_start_on_a_decision_keeps_its_diamond():
    """El paso de `start` no se vuelve el nodo inicial: el inicial es propio y fluye a el."""
    spec = {"id": "activity.t", "type": "activity", "data": {"start": "d", "end": "end", "steps": {
        "d": {"label": "Go?", "kind": "decision", "branches": {"yes": "end", "no": "d"}}}}}
    elements = {e["id"]: e for e in spec_elements(spec)}
    assert elements["d"]["kind"] == "decision" and "initial" not in elements["d"]["data"]
    assert ("__initial", "d", "next") in [(e["from"], e["to"], e["relation"]) for e in spec_edges(spec)]


def test_activity_end_that_is_a_step_is_not_duplicated():
    spec = {"id": "activity.t", "type": "activity", "data": {"start": "a", "end": "done", "steps": {"a": {"next": "done"}, "done": {"label": "Done"}}}}
    elements = spec_elements(spec)
    ids = [e["id"] for e in elements]
    assert ids.count("done") == 1 and "__final" in ids
    assert next(e for e in elements if e["id"] == "done")["data"] == {}


def test_deployment_protocol_is_an_attribute_not_a_relation_type():
    """`:5432` y `Postgres :5432` son la misma relacion `connects`; el protocolo va en attributes y rotulo."""
    spec = {"id": "deployment.t", "type": "deployment", "data": {"connections": [
        {"from": "api", "to": "db", "protocol": ":5432"}, {"from": "ui", "to": "db", "protocol": "Postgres :5432"}, {"from": "ui", "to": "api"}]}}
    edges = spec_edges(spec)
    assert {e["relation"] for e in edges} == {"connects"}
    assert [e["attributes"].get("protocol") for e in edges] == [":5432", "Postgres :5432", None]
    assert [e["label"] for e in edges] == [":5432", "Postgres :5432", ""]
