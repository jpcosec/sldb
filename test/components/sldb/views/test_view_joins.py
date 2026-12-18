"""`joins` in a ViewDoc section: a row's list of references resolved against another section.

Two worked cases from deskops: the phases of a board (each phase lists its tasks, an unresolved
one is an error, and the tasks naming the phase are added) and a task's inherited pills and
atoms (references in any form, the board's pills added after, unresolved atoms skipped).
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import pytest

import sldb.api as api
from sldb.store.io import invalidate_index_cache
from sldb.store.runtime_cache import invalidate_runtime_cache

MODULE = "sldb_view_joins_models"
MODELS = '''from typing import Any
from pydantic import Field
from sldb.models.structured_doc import StructuredNLDoc


class Task(StructuredNLDoc):
    __template__ = "---\\nstatus: ⸢rev•status⸥\\ncurrent_node: ⸢optrev•current_node⸥\\nphase: ⸢optrev•phase⸥\\npills: ⸢rev•pills⸥\\natoms: ⸢rev•atoms⸥\\n---\\n\\n# ⸢rev•title⸥"
    title: str = Field(description="Title.")
    status: str = Field(default="open", description="Status.")
    current_node: str = Field(default="", description="Node.")
    phase: str = Field(default="", description="Phase id.")
    pills: list[str] = Field(default_factory=list, description="Pill references.")
    atoms: list[str] = Field(default_factory=list, description="Atom references.")


class Board(StructuredNLDoc):
    __template__ = "---\\nphases: ⸢rev•phases⸥\\npills: ⸢rev•pills⸥\\n---\\n\\n# ⸢rev•title⸥"
    title: str = Field(description="Title.")
    phases: list[dict[str, Any]] = Field(default_factory=list, description="Phases.")
    pills: list[str] = Field(default_factory=list, description="Pills of the whole board.")


class Pill(StructuredNLDoc):
    __template__ = "---\\nid: ⸢optrev•id⸥\\n---\\n\\n# ⸢rev•title⸥"
    title: str = Field(description="Title.")
    id: str = Field(default="", description="Pill id.")
'''


class World:
    def __init__(self, base: Path) -> None:
        self.root, self.py = base / "world", str(base)
        self.root.mkdir()
        self.store = api.init_store(self.root).store_path
        for model in ("Task", "Board", "Pill"):
            api.add_model(self.store, f"{MODULE}:{model}", self.py)
        api.add_model(self.store, "sldb.models.notation_models:ViewDoc", self.py)

    def doc(self, model: str, name: str, payload: dict, folder: str = "") -> None:
        api.create_document(self.store, model, self.root / (folder or model.lower()) / f"{name}.md", payload, name, self.py)

    def view(self, sections: list[dict[str, Any]]) -> dict[str, Any]:
        self.doc("ViewDoc", "v", {"id": "v", "name": "v", "title": "V", "sections": sections})
        return api.run_view(self.store, "v")["sections"]


@pytest.fixture
def world(tmp_path: Path):
    sys.modules.pop(MODULE, None)
    (tmp_path / f"{MODULE}.py").write_text(MODELS, encoding="utf-8")
    yield World(tmp_path)
    sys.modules.pop(MODULE, None)
    invalidate_index_cache()
    invalidate_runtime_cache()


TASKS = {"select": {"model": "Task"}, "fields": ["title", "status", "current_node", "phase", "complete"],
         "computed": [{"name": "complete", "expr": 'status = "closed" or current_node = "complete"'}]}


def test_phases_resolve_their_tasks_report_the_unresolved_and_add_the_tasks_naming_them(world):
    world.doc("Task", "t1", {"title": "T1", "status": "closed"})
    world.doc("Task", "t5", {"title": "T5", "phase": "p1"})
    world.doc("Task", "t1b", {"title": "T1b", "phase": "p1", "current_node": "complete"})
    world.doc("Board", "board", {"title": "B", "phases": [{"id": "p1", "tasks": ["t1", "t9"]}]})
    join = {"over": "phases", "from_field": "tasks", "section": "tasks", "as": "tasks", "back_by": "phase",
            "error": "phase task does not resolve: {ref}", "complete": "complete"}
    sections = world.view([{"key": "board", "select": {"model": "Board"}, "fields": ["phases"], "joins": [join]}, {"key": "tasks", **TASKS}])
    [board] = sections["board"]["rows"]
    [phase] = board["fields"]["phases"]
    assert [e.get("export_id") or e["ref"] for e in phase["tasks"]] == ["Task:t1", "t9", "Task:t1b", "Task:t5"]
    assert phase["tasks"][1] == {"ref": "t9", "resolved": False, "complete": False}
    assert phase["tasks"][0]["fields"]["complete"] is True and phase["complete"] is False
    assert board["errors"] == [{"reference": "t9", "cause": "phase task does not resolve: t9"}]


def test_inherited_pills_resolve_in_any_form_add_the_boards_and_unresolved_atoms_are_skipped(world):
    for name in ("p1", "p2", "p3", "p4"):
        world.doc("Pill", name, {"title": name.upper(), "id": name.upper()}, folder="pills")
    world.doc("Board", "board", {"title": "B", "pills": ["P1", "P4"]})
    world.doc("Task", "t1", {"title": "T1", "pills": ["P1", "pills/p2.md", "Pill:p3"], "atoms": ["P2", "A9"]})
    pills = {"over": "self", "from_field": "pills", "section": "pills", "as": "pills", "source": "task", "unresolved": "skip",
             "also": {"section": "board", "from_field": "pills", "source": "board"}}
    atoms = {"from_field": "atoms", "section": "pills", "as": "atoms", "unresolved": "skip"}
    sections = world.view([
        {"key": "cards", "select": {"model": "Task"}, "fields": ["title", "pills", "atoms"], "joins": [pills, atoms]},
        {"key": "pills", "select": {"model": "Pill"}, "fields": ["id", "title"]},
        {"key": "board", "select": {"model": "Board"}, "fields": ["pills"]},
    ])
    [card] = sections["cards"]["rows"]
    assert [(e["export_id"], e["source"]) for e in card["pills"]] == [("Pill:p1", "task"), ("Pill:p2", "task"), ("Pill:p3", "task"), ("Pill:p4", "board")]
    assert card["pills"][0]["fields"] == {"id": "P1", "title": "P1"} and card["pills"][0]["address"] == "st/Pill/p1"
    assert [e["export_id"] for e in card["atoms"]] == ["Pill:p2"] and "errors" not in card


def test_a_join_must_name_a_section_of_the_view(world):
    with pytest.raises(Exception, match="a join names"):
        world.view([{"key": "cards", "select": {"model": "Task"}, "joins": [{"from_field": "pills", "section": "nope", "as": "pills"}]}])
