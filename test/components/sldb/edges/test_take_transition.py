"""`take_transition` and the state machine (pedidos C2 y máquina de estados de deskops).

A ticket moves open -> review (when it has an owner, setting `status: reviewing`) -> done
(terminal: the state becomes `final`); review -> open is a `manual` edge, taken only when
named. One call evaluates the edge, moves the state, appends the history and writes; any other
write that moves the state or the history is refused.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

import sldb.api as api
from sldb.edges.take_transition import take_transition
from sldb.cli import main as cli_main
from sldb.core.exceptions import SLDBDocumentTargetError, SLDBModelError, SLDBValidationError

MODULE = "sldb_take_transition_models"
MODELS = '''from pydantic import Field
from sldb.models.structured_doc import StructuredNLDoc


class State(StructuredNLDoc):
    __template__ = "# ⸢rev•title⸥"
    title: str = Field(description="Title.")


class Ticket(StructuredNLDoc):
    __state_machine__ = {"state": "state", "states": "State", "history": "history", "initial": "open", "final": "closed"}
    __template__ = "---\\nstate: ⸢rev•state⸥\\nstatus: ⸢rev•status⸥\\nowner: ⸢rev•owner⸥\\nhistory: ⸢rev,list•history⸥\\n---\\n\\n# ⸢rev•title⸥"
    title: str = Field(description="Title.")
    state: str = Field(default="", description="Current state.")
    status: str = Field(default="", description="Status.")
    owner: str = Field(default="", description="Owner.")
    history: list[str] = Field(default_factory=list, description="Transitions taken.")


class BadTicket(StructuredNLDoc):
    __state_machine__ = {"state": "nowhere", "states": "State"}
    __template__ = "# ⸢rev•title⸥"
    title: str = Field(description="Title.")
'''


@pytest.fixture
def store(tmp_path: Path):
    sys.modules.pop(MODULE, None)
    (tmp_path / f"{MODULE}.py").write_text(MODELS, encoding="utf-8")
    sys.path.insert(0, str(tmp_path))
    root, py = tmp_path / "desk", str(tmp_path)
    root.mkdir()
    sp = api.init_store(root).store_path
    for model in ("State", "Ticket"):
        api.add_model(sp, f"{MODULE}:{model}", py)
    api.init_relations(sp, py)

    def create(model: str, name: str, payload: dict) -> None:
        api.create_document(sp, model, root / f"{name}.md", payload, name, py)

    for state in ("open", "review", "done"):
        create("State", state, {"title": state})
    for verb in ("submits", "finishes", "reopens"):
        create("RelationTypeDoc", f"rt-{verb}", {"title": verb, "name": verb, "source_types": ["State"], "target_types": ["State"], "condition": "", "description": f"{verb}."})
    edges = (("e-submit", "open", "review", "submits", "has(owner)", {"sets": {"status": "reviewing"}}),
             ("e-finish", "review", "done", "finishes", "", {"terminal": True}),
             ("e-reopen", "review", "open", "reopens", "", {"manual": True}))
    for name, source, target, verb, condition, attributes in edges:
        create("RelationDoc", name, {"title": name, "source_id": f"State:{source}", "target_id": f"State:{target}", "relation_type": verb, "condition": condition, "attributes": attributes})
    create("Ticket", "t1", {"title": "t1"})
    yield sp, py
    sys.path.remove(py)
    sys.modules.pop(MODULE, None)


def _ticket(sp: Path, py: str) -> dict:
    return api.extract_document_payload(sp, py, "Ticket/t1")


def test_a_transition_moves_the_state_applies_its_sets_and_appends_the_history(store) -> None:
    sp, py = store
    blocked = take_transition(sp, "t1", pythonpath=py)
    assert (blocked.taken, blocked.source, [w["relation"] for w in blocked.waiting]) == (False, "open", ["submits"])
    payload = _ticket(sp, py)
    api.save_document_payload(sp, "Ticket", "t1", {**payload, "owner": "ana"}, py)
    taken = take_transition(sp, "t1", pythonpath=py)
    assert (taken.taken, taken.target, taken.relation) == (True, "review", "submits")
    after = _ticket(sp, py)
    assert (after["state"], after["status"], after["history"]) == ("review", "reviewing", ["submits"])


def test_a_manual_edge_is_taken_only_when_named_and_a_terminal_one_leads_to_final(store) -> None:
    sp, py = store
    api.save_document_payload(sp, "Ticket", "t1", {**_ticket(sp, py), "owner": "ana"}, py)
    take_transition(sp, "t1", pythonpath=py)
    back = take_transition(sp, "t1", relation="reopens", note="missing tests", pythonpath=py)
    assert (back.target, _ticket(sp, py)["history"]) == ("open", ["submits", "reopens: missing tests"])
    take_transition(sp, "t1", pythonpath=py)
    assert take_transition(sp, "t1", pythonpath=py).target == "closed"
    assert _ticket(sp, py)["state"] == "closed"
    with pytest.raises(SLDBDocumentTargetError, match="no transition leaves it"):
        take_transition(sp, "t1", pythonpath=py)


def test_a_dry_run_writes_nothing(store) -> None:
    sp, py = store
    api.save_document_payload(sp, "Ticket", "t1", {**_ticket(sp, py), "owner": "ana"}, py)
    report = take_transition(sp, "t1", pythonpath=py, dry_run=True)
    assert (report.taken, report.target, report.dry_run) == (True, "review", True)
    assert _ticket(sp, py)["state"] == ""


def test_an_on_transition_error_blocks_every_edge(store) -> None:
    sp, py = store
    api.add_model(sp, "sldb.models.rule_doc:RuleDoc", py)
    rule = {"title": "titled", "subject": "model <= Ticket", "condition": 'title != "t1"', "severity": "error", "moment": "on_transition"}
    api.create_document(sp, "RuleDoc", sp.parent / "rules" / "titled.md", rule, "titled", py)
    api.save_document_payload(sp, "Ticket", "t1", {**_ticket(sp, py), "owner": "ana"}, py)
    blocked = take_transition(sp, "t1", pythonpath=py)
    assert (blocked.taken, [f["code"] for f in blocked.findings]) == (False, ["rules/titled"])


def test_a_write_that_moves_the_state_or_the_history_is_refused(store) -> None:
    sp, py = store
    payload = _ticket(sp, py)
    with pytest.raises(SLDBValidationError, match="only by taking a transition"):
        api.save_document_payload(sp, "Ticket", "t1", {**payload, "state": "done"}, py)
    with pytest.raises(SLDBValidationError, match="only by taking a transition"):
        api.save_document_payload(sp, "Ticket", "t1", {**payload, "history": ["finishes"]}, py)
    with pytest.raises(SLDBValidationError, match="starts with an empty"):
        api.create_document(sp, "Ticket", sp.parent / "t2.md", {"title": "t2", "state": "done"}, "t2", py)
    api.create_document(sp, "Ticket", sp.parent / "t3.md", {"title": "t3", "state": "open"}, "t3", py)


def test_a_wrong_declaration_is_refused_at_registration(store) -> None:
    sp, py = store
    with pytest.raises(SLDBModelError, match="__state_machine__"):
        api.add_model(sp, f"{MODULE}:BadTicket", py)


def test_the_cli_takes_a_transition(store, capsys) -> None:
    sp, py = store
    api.save_document_payload(sp, "Ticket", "t1", {**_ticket(sp, py), "owner": "ana"}, py)
    assert cli_main(["edges", "take", "t1", "--store", str(sp), "--pythonpath", py, "--format", "json"]) == 0
    assert json.loads(capsys.readouterr().out)["target"] == "review"
    assert cli_main(["edges", "take", "t1", "--relation", "submits", "--store", str(sp), "--pythonpath", py]) == 1
    assert "no transition taken" in capsys.readouterr().out


def _git(root: Path, *args: str) -> str:
    import subprocess

    return subprocess.run(["git", "-c", "user.email=t@t", "-c", "user.name=t", *args], cwd=root, check=True, capture_output=True, text=True).stdout


def _commit(root: Path, message: str) -> str:
    _git(root, "add", "-A")
    _git(root, "commit", "-q", "-m", message)
    return _git(root, "rev-parse", "HEAD").strip()


def test_the_history_check_passes_taken_transitions_and_catches_a_hand_edit(store) -> None:
    sp, py = store
    root = sp.parent
    _git(root, "init", "-q")
    start = _commit(root, "start")
    api.save_document_payload(sp, "Ticket", "t1", {**_ticket(sp, py), "owner": "ana"}, py)
    take_transition(sp, "t1", pythonpath=py)
    take_transition(sp, "t1", relation="reopens", note="again", pythonpath=py)
    take_transition(sp, "t1", pythonpath=py)
    taken = _commit(root, "taken")
    assert api.state_history_check(sp, start, pythonpath=py) == []

    path = root / "t1.md"
    text = path.read_text(encoding="utf-8")
    path.write_text(text.replace("state: review", "state: closed").replace("- submits\n- reopens: again\n- submits", "- submits\n- reopens: again\n- submits\n- submits"), encoding="utf-8")
    _commit(root, "hand edit")
    found = api.state_history_check(sp, taken, pythonpath=py)
    assert [(f.code, f.subject) for f in found] == [("states/untaken-change", "Ticket:t1")]
    assert cli_main(["edges", "states-check", "--since", taken, "--store", str(sp), "--pythonpath", py]) == 1


def test_the_history_check_catches_a_rewritten_history(store) -> None:
    sp, py = store
    root = sp.parent
    _git(root, "init", "-q")
    api.save_document_payload(sp, "Ticket", "t1", {**_ticket(sp, py), "owner": "ana"}, py)
    take_transition(sp, "t1", pythonpath=py)
    first = _commit(root, "submitted")
    path = root / "t1.md"
    path.write_text(path.read_text(encoding="utf-8").replace("- submits", "- finishes"), encoding="utf-8")
    _commit(root, "rewritten")
    assert "rewritten" in api.state_history_check(sp, first, pythonpath=py)[0].what
