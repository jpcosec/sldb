import yaml
from pathlib import Path
from sldb.models.notation.diagram_specs.activity import ActivityDiagram

FIXTURE = Path(__file__).parents[3] / "project" / "fixtures" / "specs" / "activity.validation.yml"

def test_activity_loads():
    data = yaml.safe_load(FIXTURE.read_text())
    d = ActivityDiagram.model_validate(data)
    assert d.id == "activity.validation"
    assert d.data.start == "load_basket"
    assert d.data.end == "end"

def test_activity_steps():
    data = yaml.safe_load(FIXTURE.read_text())
    d = ActivityDiagram.model_validate(data)
    assert "load_basket" in d.data.steps
    assert d.data.steps["load_basket"].label == "Load basket"
    assert d.data.steps["load_basket"].next == "calculate_price"

def test_activity_loop_without_start_or_end_loads():
    # Un lazo no tiene primer ni ultimo paso: `start` y `end` son opcionales.
    d = ActivityDiagram.model_validate({
        "id": "activity.loop", "title": "Loop", "type": "activity", "version": "1",
        "data": {"steps": {
            "a": {"label": "A", "next": "b"},
            "b": {"label": "B", "next": "a"},
        }},
    })
    assert d.data.start is None and d.data.end is None
    assert d.data.steps["a"].next == "b" and d.data.steps["b"].next == "a"

def test_activity_decision_step():
    data = yaml.safe_load(FIXTURE.read_text())
    d = ActivityDiagram.model_validate(data)
    step = d.data.steps["check_validity"]
    assert step.kind == "decision"
    assert step.branches["yes"] == "export_summary"
    assert step.branches["no"] == "show_errors"
