"""`stores check` reports an absolute machine path held in a declared reference field, and `--apply` rewrites it.

A reference field (`__references__`, `__containment__`, `__reference_models__`) that holds
`/home/jp/.../n1.md` is tied to that machine and that checkout: a path under the store's own
project root becomes relative to it, a path under a linked store's root becomes `<link>:<path>`
(the link resolved by `link_path.resolve_link`, which falls back to the machine's catalog by
the link's name), and a path from another machine is rewritten only when what follows the
folder that holds this project names exactly one candidate root. Anything else stays an
alert naming why it was not rewritten, and `--apply` leaves it untouched.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

import sldb.api as api
from sldb.cli import main

MODULE = "sldb_absolute_ref_models"
MODELS = '''from pydantic import Field
from sldb.models.structured_doc import StructuredNLDoc


class Note(StructuredNLDoc):
    __template__ = "# ⸢rev•title⸥\\n\\n⸢rev•body⸥"
    title: str = Field(description="Title.")
    body: str = Field(default="", description="Body.")


class Linked(StructuredNLDoc):
    __references__ = ["about"]
    __containment__ = {"steps": ["Note"]}
    __template__ = "---\\nabout: ⸢rev•about⸥\\nsteps: ⸢rev,list•steps⸥\\n---\\n\\n# ⸢rev•title⸥"
    title: str = Field(description="Title.")
    about: str = Field(default="", description="Referenced path or document.")
    steps: list = Field(default_factory=list, description="Contained paths.")
'''


class World:
    def __init__(self, base: Path) -> None:
        self.base = base
        self.root, self.py = base / "world", str(base)
        self.root.mkdir()
        self.store = api.init_store(self.root).store_path
        for model in ("Note", "Linked"):
            api.add_model(self.store, f"{MODULE}:{model}", self.py)
        api.create_document(self.store, "Note", self.root / "n1.md", {"title": "n1", "body": "text"}, "n1", self.py)
        api.create_document(self.store, "Note", self.root / "n2.md", {"title": "n2", "body": "text"}, "n2", self.py)

    def link(self, name: str, about: str = "", steps: list | None = None) -> None:
        api.create_document(self.store, "Linked", self.root / f"{name}.md", {"title": name, "about": about, "steps": steps or []}, name, self.py)

    def absolute_findings(self) -> list[dict]:
        found = api.check_store(self.store, self.root, self.py)
        return [a for a in found["alerts"] if a["code"] == "store/absolute-path"]

    def apply_check(self, capsys) -> int:
        code = main(["stores", "check", "--store", str(self.store), "--pythonpath", self.py, "--apply"])
        capsys.readouterr()
        return code

    def text(self, name: str) -> str:
        return (self.root / f"{name}.md").read_text(encoding="utf-8")


@pytest.fixture
def world(tmp_path: Path) -> World:
    (tmp_path / f"{MODULE}.py").write_text(MODELS, encoding="utf-8")
    sys.path.insert(0, str(tmp_path))
    try:
        yield World(tmp_path)
    finally:
        sys.path.remove(str(tmp_path))
        sys.modules.pop(MODULE, None)


def test_an_absolute_reference_under_the_own_root_is_reported_as_relative(world: World) -> None:
    world.link("l1", about=str(world.root / "n1.md"))
    (finding,) = world.absolute_findings()
    assert finding["subject"] == "Linked:l1"
    assert finding["document"] == "l1"
    assert "'about'" in finding["what"]
    assert str(world.root / "n1.md") in finding["what"]
    assert "becomes n1.md" in finding["what"]


def test_apply_rewrites_an_absolute_reference_to_the_relative_path(world: World, capsys) -> None:
    world.link("l1", about=str(world.root / "n1.md"), steps=["Note:n1", str(world.root / "n2.md")])
    assert world.apply_check(capsys) == 0
    text = world.text("l1")
    assert "about: n1.md" in text
    assert "n2.md" in text
    assert str(world.root) not in text
    assert world.absolute_findings() == []


def test_an_absolute_reference_from_another_machine_resolves_by_the_ecosystem_folder(world: World, capsys) -> None:
    foreign = f"/home/otro/proyectos/{world.root.parent.name}/{world.root.name}/n1.md"
    world.link("l1", about=foreign)
    (finding,) = world.absolute_findings()
    assert "becomes n1.md" in finding["what"]
    assert world.apply_check(capsys) == 0
    assert "about: n1.md" in world.text("l1")


def test_an_absolute_reference_under_a_linked_store_becomes_link_and_relative(world: World, capsys) -> None:
    other = world.base / "shared"
    other.mkdir()
    (other / "doc.md").write_text("# shared\n", encoding="utf-8")
    api.link_store(world.store, api.init_store(other).store_path, "shared")
    world.link("l1", about=str(other / "doc.md"))
    (finding,) = world.absolute_findings()
    assert "becomes shared:doc.md" in finding["what"]
    assert world.apply_check(capsys) == 0
    assert "about: shared:doc.md" in world.text("l1")
    assert world.absolute_findings() == []


def test_an_absolute_reference_no_candidate_root_names_is_reported_and_left_alone(world: World, capsys) -> None:
    world.link("l1", about="/sin/raiz/conocida/ejemplo.md")
    (finding,) = world.absolute_findings()
    assert "not rewritten" in finding["what"]
    assert world.apply_check(capsys) == 0
    assert "about: /sin/raiz/conocida/ejemplo.md" in world.text("l1")
    assert len(world.absolute_findings()) == 1


def test_a_relative_reference_is_not_reported(world: World) -> None:
    world.link("l1", about="n1.md", steps=["Note:n1"])
    assert world.absolute_findings() == []
