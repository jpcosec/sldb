import pytest
from pathlib import Path
from sldb.models.notation.diagram_specs.loader import load
from sldb.models.notation.diagram_specs.validator import validate
from sldb.notations.exceptions import ValidationError
from sldb.models.notation.diagram_specs.activity import ActivityData, ActivityDiagram, StepModel
from sldb.models.notation.diagram_specs.component import ComponentData, ComponentDiagram, EdgeModel, NodeModel
from sldb.models.notation.diagram_specs.deployment import ArtifactModel, ConnectionModel, DeploymentData, DeploymentDiagram, DeploymentNodeModel
from sldb.models.notation.diagram_specs.matrix import MatrixComponentModel, MatrixData, MatrixDiagram, MatrixStageModel, MatrixViewModel
from sldb.models.notation.diagram_specs.sequence import MessageModel, ParticipantModel, SequenceData, SequenceDiagram
from sldb.models.notation.diagram_specs.state import StateData, StateDiagram, StateModel, TransitionModel

FIXTURES = Path(__file__).parents[3] / "project" / "fixtures" / "specs"
INVALID  = FIXTURES / "invalid"

def test_valid_component_passes():   validate(load(FIXTURES / "component.quotation.yml"))
def test_valid_sequence_passes():    validate(load(FIXTURES / "sequence.create-quotation.yml"))
def test_valid_state_passes():       validate(load(FIXTURES / "state.quotation.yml"))
def test_valid_activity_passes():    validate(load(FIXTURES / "activity.validation.yml"))
def test_valid_deployment_passes():  validate(load(FIXTURES / "deployment.runtime.yml"))
def test_valid_matrix_passes():      validate(load(FIXTURES / "matrix.quotation-view.yml"))

def test_unknown_node_raises():
    with pytest.raises(ValidationError, match="MissingNode"):
        validate(load(INVALID / "unknown_node.yml"))

def test_unknown_stage_raises():
    with pytest.raises(ValidationError, match="nonexistent_stage"):
        validate(load(INVALID / "unknown_stage.yml"))

def test_bad_activity_step_raises():
    with pytest.raises(ValidationError, match="nonexistent_step"):
        validate(load(INVALID / "bad_activity.yml"))

def test_bad_deployment_artifact_raises():
    with pytest.raises(ValidationError, match="missing_artifact"):
        validate(load(INVALID / "bad_deployment.yml"))

def test_bad_sequence_participant_raises():
    with pytest.raises(ValidationError, match="GhostComponent"):
        validate(load(INVALID / "bad_sequence.yml"))

def test_bad_state_transition_raises():
    with pytest.raises(ValidationError, match="nonexistent_state"):
        validate(load(INVALID / "bad_state.yml"))


def test_component_unknown_target_raises():
    diagram = ComponentDiagram(
        id="c",
        title="c",
        type="component",
        version="1",
        data=ComponentData(
            nodes={"A": NodeModel(label="A")},
            edges=[EdgeModel(**{"from": "A", "to": "B"})],
        ),
    )
    with pytest.raises(ValidationError, match="unknown node 'B'"):
        validate(diagram)



def test_component_unknown_source_raises():
    diagram = ComponentDiagram(
        id="c2",
        title="c2",
        type="component",
        version="1",
        data=ComponentData(
            nodes={"A": NodeModel(label="A")},
            edges=[EdgeModel(**{"from": "Ghost", "to": "A"})],
        ),
    )
    with pytest.raises(ValidationError, match="unknown node 'Ghost'"):
        validate(diagram)


def test_sequence_unknown_sender_raises():
    diagram = SequenceDiagram(
        id="s",
        title="s",
        type="sequence",
        version="1",
        data=SequenceData(
            participants=[ParticipantModel(id="A")],
            messages=[MessageModel(**{"from": "Ghost", "to": "A", "message": "hi"})],
        ),
    )
    with pytest.raises(ValidationError, match="unknown participant 'Ghost'"):
        validate(diagram)


def test_state_initial_and_target_errors_raise():
    bad_initial = StateDiagram(
        id="st1",
        title="st1",
        type="state",
        version="1",
        data=StateData(
            entity="Order",
            initial="missing",
            states=[StateModel(id="open", label="Open")],
            transitions=[],
        ),
    )
    with pytest.raises(ValidationError, match="Initial state 'missing'"):
        validate(bad_initial)

    bad_target = StateDiagram(
        id="st2",
        title="st2",
        type="state",
        version="1",
        data=StateData(
            entity="Order",
            initial="open",
            states=[StateModel(id="open", label="Open")],
            transitions=[TransitionModel(**{"from": "open", "to": "closed", "on": "finish"})],
        ),
    )
    with pytest.raises(ValidationError, match="unknown state 'closed'"):
        validate(bad_target)

    bad_source = StateDiagram(
        id="st3",
        title="st3",
        type="state",
        version="1",
        data=StateData(
            entity="Order",
            initial="open",
            states=[StateModel(id="open", label="Open")],
            transitions=[TransitionModel(**{"from": "ghost", "to": "open", "on": "rewind"})],
        ),
    )
    with pytest.raises(ValidationError, match="unknown state 'ghost'"):
        validate(bad_source)


def _state(states, transitions, initial="a"):
    return StateDiagram(
        id="stx", title="stx", type="state", version="1",
        data=StateData(entity="E", initial=initial, states=states, transitions=transitions),
    )


def test_state_contains_malformed_raises():
    # un hijo que no existe, un estado que se contiene, un hijo con dos padres y un ciclo
    unknown = _state([StateModel(id="a", label="A", contains=["ghost"])], [])
    with pytest.raises(ValidationError, match="contains unknown state 'ghost'"):
        validate(unknown)

    itself = _state([StateModel(id="a", label="A", contains=["a"])], [])
    with pytest.raises(ValidationError, match="contains itself"):
        validate(itself)

    two_parents = _state([
        StateModel(id="a", label="A", contains=["c"]),
        StateModel(id="b", label="B", contains=["c"]),
        StateModel(id="c", label="C"),
    ], [])
    with pytest.raises(ValidationError, match="contained by both 'a' and 'b'"):
        validate(two_parents)

    cycle = _state([
        StateModel(id="a", label="A", contains=["b"]),
        StateModel(id="b", label="B", contains=["a"]),
    ], [])
    with pytest.raises(ValidationError, match="containment has a cycle"):
        validate(cycle)


def test_state_nested_initial_raises():
    # la inicial contenida deja a su región con una y a la de arriba sin la suya: una por región
    nested = _state(
        [StateModel(id="a", label="A", contains=["b"]), StateModel(id="b", label="B")],
        [TransitionModel(**{"from": "b", "to": "a", "on": "out"})],
        initial="b",
    )
    with pytest.raises(ValidationError, match="single initial"):
        validate(nested)


def test_state_scxml_constructions_pass():
    # parallel con dos regiones (cada una con su initial), history shallow/deep contenidas,
    # final con donedata alcanzable, una internal a un descendiente y una sin evento
    diagram = _state([
        StateModel(id="p", label="P", parallel=True, contains=["r1", "r2"]),
        StateModel(id="r1", label="R1", initial="a", contains=["a", "h1"], onentry=["enter()"]),
        StateModel(id="a", label="A"),
        StateModel(id="h1", label="H1", history="shallow"),
        StateModel(id="r2", label="R2", initial="b", contains=["b", "h2"], onexit=["exit()"]),
        StateModel(id="b", label="B"),
        StateModel(id="h2", label="H2", history="deep"),
        StateModel(id="done", label="Done", final=True, donedata={"outcome": "ready"}),
    ], [
        TransitionModel(**{"from": "r1", "to": "h1", "type": "internal"}),
        TransitionModel(**{"from": "p", "to": "done", "guard": "both done"}),  # sin evento ni on
    ], initial="p")
    validate(diagram)


def test_state_scxml_malformed_raises():
    parallels = [
        # un parallel necesita al menos dos regiones, y no tiene initial unico
        ([StateModel(id="a", label="A", parallel=True, contains=["b"]), StateModel(id="b", label="B")],
         [], "a", "at least two regions"),
        ([StateModel(id="a", label="A", parallel=True, initial="b", contains=["b", "c"]),
          StateModel(id="b", label="B"), StateModel(id="c", label="C")], [], "a", "no single initial"),
        # el initial por compuesto debe ser un hijo, y no un history
        ([StateModel(id="a", label="A", initial="ghost", contains=["b"]), StateModel(id="b", label="B")],
         [], "a", "not in its contains"),
        ([StateModel(id="a", label="A", initial="h", contains=["b", "h"]), StateModel(id="b", label="B"),
          StateModel(id="h", label="H", history="deep")],
         [TransitionModel(**{"from": "a", "to": "b", "on": "go"})], "a", "history state"),
        # donedata solo en un final; un final es hoja y sin salida
        ([StateModel(id="a", label="A"), StateModel(id="b", label="B", donedata={"outcome": "x"})],
         [TransitionModel(**{"from": "a", "to": "b", "on": "go"})], "a", "carries donedata but is not final"),
        ([StateModel(id="a", label="A"), StateModel(id="b", label="B", final=True, contains=["c"]),
          StateModel(id="c", label="C")],
         [TransitionModel(**{"from": "a", "to": "b", "on": "go"})], "a", "must be a leaf"),
        ([StateModel(id="a", label="A"), StateModel(id="b", label="B", final=True)],
         [TransitionModel(**{"from": "a", "to": "b", "on": "go"}),
          TransitionModel(**{"from": "b", "to": "a", "on": "back"})], "a", "outgoing transition"),
        # un history vive contenido en su compuesto
        ([StateModel(id="a", label="A"), StateModel(id="h", label="H", history="shallow")],
         [TransitionModel(**{"from": "a", "to": "h", "on": "go"})], "a", "must be contained"),
        # internal: fuente compuesta y destino descendiente estricto
        ([StateModel(id="a", label="A"), StateModel(id="b", label="B")],
         [TransitionModel(**{"from": "a", "to": "b", "type": "internal"})], "a", "requires a composite source"),
        ([StateModel(id="a", label="A"), StateModel(id="p", label="P", contains=["b"]),
          StateModel(id="b", label="B"), StateModel(id="z", label="Z")],
         [TransitionModel(**{"from": "a", "to": "p", "on": "go"}),
          TransitionModel(**{"from": "p", "to": "z", "type": "internal"})], "a", "must be a descendant"),
    ]
    for states, transitions, initial, pattern in parallels:
        with pytest.raises(ValidationError, match=pattern):
            validate(_state(states, transitions, initial=initial))


def test_state_unreachable_final_raises():
    # `c` es hoja sin salida (final) y ninguna transición lo alcanza desde la inicial
    diagram = _state(
        [StateModel(id="a", label="A"), StateModel(id="b", label="B"), StateModel(id="c", label="C")],
        [TransitionModel(**{"from": "a", "to": "b", "on": "go"})],
    )
    with pytest.raises(ValidationError, match="Final state 'c' is unreachable"):
        validate(diagram)

    # un final alcanzado a través de un compuesto (entrar al contenedor alcanza a sus hojas) valida
    composite = _state(
        [StateModel(id="a", label="A"), StateModel(id="p", label="P", contains=["c"]), StateModel(id="c", label="C")],
        [TransitionModel(**{"from": "a", "to": "p", "on": "go"})],
    )
    validate(composite)


def test_activity_missing_start_raises():
    diagram = ActivityDiagram(
        id="a1",
        title="a1",
        type="activity",
        version="1",
        data=ActivityData(
            start="missing",
            end="end",
            steps={"step1": StepModel(label="Step 1", next="end")},
        ),
    )
    with pytest.raises(ValidationError, match="Start step 'missing'"):
        validate(diagram)

    bad_branch = ActivityDiagram(
        id="a2",
        title="a2",
        type="activity",
        version="1",
        data=ActivityData(
            start="step1",
            end="end",
            steps={"step1": StepModel(label="Decide", kind="decision", branches={"yes": "ghost"})},
        ),
    )
    with pytest.raises(ValidationError, match="target 'ghost' unknown"):
        validate(bad_branch)


def test_activity_loop_without_start_or_end_passes():
    loop = ActivityDiagram(
        id="loop", title="Loop", type="activity", version="1",
        data=ActivityData(steps={
            "a": StepModel(label="A", next="b"),
            "b": StepModel(label="B", next="a"),
        }),
    )
    validate(loop)
    # Sin `end`, un `next` a un destino que no es un paso sigue siendo desconocido.
    dangling = ActivityDiagram(
        id="loop2", title="Loop", type="activity", version="1",
        data=ActivityData(steps={"a": StepModel(label="A", next="end")}),
    )
    with pytest.raises(ValidationError, match="next 'end' unknown"):
        validate(dangling)


def test_deployment_unknown_connection_target_raises():
    diagram = DeploymentDiagram(
        id="d1",
        title="d1",
        type="deployment",
        version="1",
        data=DeploymentData(
            nodes={"server": DeploymentNodeModel(label="Server", contains=["api"])},
            artifacts={"api": ArtifactModel(label="API")},
            connections=[ConnectionModel(**{"from": "api", "to": "ghost"})],
        ),
    )
    with pytest.raises(ValidationError, match="unknown node or artifact 'ghost'"):
        validate(diagram)

    bad_source = DeploymentDiagram(
        id="d2",
        title="d2",
        type="deployment",
        version="1",
        data=DeploymentData(
            nodes={"server": DeploymentNodeModel(label="Server", contains=["api"])},
            artifacts={"api": ArtifactModel(label="API")},
            connections=[ConnectionModel(**{"from": "ghost", "to": "api"})],
        ),
    )
    with pytest.raises(ValidationError, match="unknown node or artifact 'ghost'"):
        validate(bad_source)


def test_matrix_nested_child_unknown_stage_raises():
    diagram = MatrixDiagram(
        id="m1",
        title="m1",
        type="component_view_matrix",
        version="1",
        data=MatrixData(
            views=[
                MatrixViewModel(
                    id="view1",
                    label="View 1",
                    stages=[MatrixStageModel(id="stage1", label="Stage 1")],
                )
            ],
            components=[
                MatrixComponentModel(
                    name="Parent",
                    children=[
                        MatrixComponentModel(
                            name="Child",
                            stages={"view1": ["ghost"]},
                        )
                    ],
                )
            ],
        ),
    )
    with pytest.raises(ValidationError, match="unknown stage 'ghost'"):
        validate(diagram)
