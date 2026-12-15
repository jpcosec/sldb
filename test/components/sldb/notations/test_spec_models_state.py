import yaml
from pathlib import Path
from sldb.models.notation.diagram_specs.state import StateDiagram, TransitionModel

FIXTURE = Path(__file__).parents[3] / "project" / "fixtures" / "specs" / "state.quotation.yml"

def test_state_loads():
    data = yaml.safe_load(FIXTURE.read_text())
    d = StateDiagram.model_validate(data)
    assert d.id == "state.quotation"
    assert d.data.entity == "Quotation"
    assert d.data.initial == "browsing"

def test_state_states():
    data = yaml.safe_load(FIXTURE.read_text())
    d = StateDiagram.model_validate(data)
    assert len(d.data.states) == 3
    assert d.data.states[0].id == "browsing"

def test_state_transitions():
    data = yaml.safe_load(FIXTURE.read_text())
    d = StateDiagram.model_validate(data)
    assert len(d.data.transitions) == 2
    t = d.data.transitions[1]
    assert t.from_ == "client_selected"
    assert t.on == "complete"
    assert t.guard == "all validations passed"


# Construcciones SCXML (W3C): parallel, initial por compuesto, final con donedata, history
# shallow/deep, onentry/onexit, transicion internal y sin evento, x-* en estados y transiciones.
SCXML_STATE = {
    "id": "state.scxml", "title": "SCXML", "type": "state", "version": "1",
    "data": {
        "entity": "Job", "initial": "p",
        "states": [
            {"id": "p", "label": "P", "parallel": True, "contains": ["r1", "r2"], "x-origen": "test",
             "refs": ["SpecDoc:state.scxml"], "atoms": ["atom-p"]},
            {"id": "r1", "label": "R1", "initial": "a", "contains": ["a", "h1"],
             "onentry": "enter()", "onexit": ["exit()"]},
            {"id": "a", "label": "A"},
            {"id": "h1", "label": "H1", "history": "shallow"},
            {"id": "r2", "label": "R2", "initial": "b", "contains": ["b", "h2"]},
            {"id": "b", "label": "B"},
            {"id": "h2", "label": "H2", "history": "deep"},
            {"id": "done", "label": "Done", "final": True, "donedata": {"outcome": "ready"}},
        ],
        "transitions": [
            {"from": "r1", "to": "h1", "type": "internal", "refs": ["SpecDoc:state.scxml"],
             "atoms": ["atom-t"], "trigger_type": "timer", "decider": "rule", "x-peso": "3"},
            {"from": "p", "to": "done", "guard": "both done"},
        ],
    },
}


def test_state_scxml_constructions_load():
    d = StateDiagram.model_validate(SCXML_STATE)
    by_id = {s.id: s for s in d.data.states}
    assert by_id["p"].parallel is True and by_id["p"].contains == ["r1", "r2"]
    assert by_id["p"].extensions == {"x-origen": "test"}
    assert by_id["r1"].initial == "a" and by_id["r2"].initial == "b"  # initial por compuesto, una por region
    assert by_id["r1"].onentry == ["enter()"] and by_id["r1"].onexit == ["exit()"]  # string -> lista
    assert by_id["h1"].history == "shallow" and by_id["h2"].history == "deep"
    assert by_id["done"].final is True and by_id["done"].donedata == {"outcome": "ready"}
    internal, eventless = d.data.transitions
    assert internal.type == "internal" and internal.on is None
    assert internal.trigger_type == "timer" and internal.decider == "rule"
    assert internal.refs == ["SpecDoc:state.scxml"] and internal.atoms == ["atom-t"]
    assert internal.extensions == {"x-peso": "3"}
    assert eventless.on is None and eventless.type == "external" and eventless.guard == "both done"  # sin evento


def test_state_transition_event_cond_and_on_guard_aliases_match():
    # `event`/`cond` son los nombres SCXML; `on`/`guard` siguen entrando como alias heredados
    scxml = TransitionModel(**{"from": "a", "to": "b", "event": "go", "cond": "x > 1"})
    alias = TransitionModel(**{"from": "a", "to": "b", "on": "go", "guard": "x > 1"})
    assert scxml.event == alias.event == "go" and scxml.cond == alias.cond == "x > 1"
    assert scxml.on == alias.on == "go" and scxml.guard == alias.guard == "x > 1"  # lectores heredados
    assert scxml.model_dump(by_alias=True)["event"] == "go" and scxml.model_dump(by_alias=True)["cond"] == "x > 1"
    assert scxml.model_dump() == alias.model_dump()
