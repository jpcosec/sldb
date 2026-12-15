"""The rules of the store that owns a model apply where the model is inherited (pedido C1 de deskops).

`pkg` owns ItemDoc and tracks a RuleDoc over it; `repo` links `pkg`, inherits ItemDoc and
registers its own NoteDoc. The owner's rule checks repo's items (not its notes, and not its
own items twice), a local rule of the same name replaces it, and an `on_write` rule of the
owner rejects a repo write.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

import sldb.api as api
from sldb.stores.rules.rule_graph import rule_graph
from sldb.stores.rules.rule_subjects import rules_of
from sldb.core.exceptions import SLDBRuleViolationError

MODULE = "sldb_linked_rules_models"
MODELS = '''from pydantic import Field
from sldb.models.structured_doc import StructuredNLDoc


class ItemDoc(StructuredNLDoc):
    __template__ = "---\\nstatus: ⸢rev•status⸥\\n---\\n\\n# ⸢rev•title⸥"
    title: str = Field(description="Title.")
    status: str = Field(default="", description="Status.")


class LocalItemDoc(ItemDoc):
    pass


class NoteDoc(StructuredNLDoc):
    __template__ = "---\\nstatus: ⸢rev•status⸥\\n---\\n\\n# ⸢rev•title⸥"
    title: str = Field(description="Title.")
    status: str = Field(default="", description="Status.")
'''
CLOSED = {"title": "closed", "subject": "model <= ItemDoc", "condition": 'status = "closed"', "severity": "error", "moment": "on_check"}


class World:
    def __init__(self, base: Path) -> None:
        self.py = str(base)
        (base / "pkg").mkdir(), (base / "repo").mkdir()
        self.pkg = api.init_store(base / "pkg").store_path
        self.repo = api.init_store(base / "repo").store_path
        api.add_model(self.pkg, f"{MODULE}:ItemDoc", self.py)
        api.add_model(self.pkg, "sldb.models.rule_doc:RuleDoc", self.py)
        api.link_store(self.repo, self.pkg, "pkg")
        api.inherit_model(self.repo, "pkg:ItemDoc")
        api.add_model(self.repo, f"{MODULE}:NoteDoc", self.py)
        api.add_model(self.repo, f"{MODULE}:LocalItemDoc", self.py)

    def doc(self, store: Path, model: str, name: str, payload: dict) -> None:
        api.create_document(store, model, store.parent / f"{name}.md", payload, name, self.py)

    def rule(self, store: Path, fields: dict) -> None:
        if store != self.pkg:
            api.add_model(store, "sldb.models.rule_doc:RuleDoc", self.py)
        api.create_document(store, "RuleDoc", store.parent / "rules" / f"{fields['title']}.md", fields, fields["title"], self.py)


@pytest.fixture
def world(tmp_path: Path):
    (tmp_path / f"{MODULE}.py").write_text(MODELS, encoding="utf-8")
    sys.path.insert(0, str(tmp_path))
    try:
        yield World(tmp_path)
    finally:
        sys.path.remove(str(tmp_path))
        sys.modules.pop(MODULE, None)


def _codes(findings) -> list[tuple[str, str]]:
    return sorted((f.code, f.subject) for f in findings if f.code.startswith("rules/"))


def test_the_owners_rule_checks_the_inherited_models_documents_only(world: World) -> None:
    world.rule(world.pkg, CLOSED)
    world.doc(world.pkg, "ItemDoc", "own", {"title": "own", "status": "open"})
    world.doc(world.repo, "ItemDoc", "open-item", {"title": "open", "status": "open"})
    world.doc(world.repo, "ItemDoc", "done-item", {"title": "done", "status": "closed"})
    world.doc(world.repo, "NoteDoc", "open-note", {"title": "note", "status": "open"})
    world.doc(world.repo, "LocalItemDoc", "local-open", {"title": "local", "status": "open"})

    rules = rules_of(rule_graph(world.repo, None))
    assert [(r["id"], r.get("store")) for r in rules] == [("pkg:RuleDoc:closed", "pkg")]
    found = _codes(api.rules_check(world.repo, pythonpath=world.py))
    assert found == [("rules/closed", "ItemDoc:open-item"), ("rules/closed", "LocalItemDoc:local-open")]


def test_a_local_rule_of_the_same_name_replaces_the_owners(world: World) -> None:
    world.rule(world.pkg, CLOSED)
    world.rule(world.repo, {**CLOSED, "condition": 'status != ""'})
    world.doc(world.repo, "ItemDoc", "open-item", {"title": "open", "status": "open"})

    assert [r["id"] for r in rules_of(rule_graph(world.repo, None))] == ["RuleDoc:closed"]
    assert _codes(api.rules_check(world.repo, pythonpath=world.py)) == []


def test_a_store_without_the_owners_models_does_not_inherit_its_rules(world: World, tmp_path: Path) -> None:
    world.rule(world.pkg, CLOSED)
    (tmp_path / "other").mkdir()
    other = api.init_store(tmp_path / "other").store_path
    api.link_store(other, world.pkg, "pkg")
    assert rules_of(rule_graph(other, None)) == []


def test_a_views_shared_rules_evaluate_the_owners_rule(world: World) -> None:
    """`row_findings` over a view's `SharedRules` applies linked rules too: `applies` asks
    the graph for the inherited models by owner (`owned_by`), which the shared wrapper
    must delegate instead of raising `AttributeError`."""
    from sldb.views.view_rules import SharedRules, row_findings

    world.rule(world.pkg, CLOSED)
    world.doc(world.repo, "ItemDoc", "open-item", {"title": "open", "status": "open"})
    world.doc(world.repo, "ItemDoc", "done-item", {"title": "done", "status": "closed"})
    world.doc(world.repo, "NoteDoc", "open-note", {"title": "note", "status": "open"})

    shared = SharedRules(rule_graph(world.repo, None))
    found = [(f["code"], f["subject"]) for f in row_findings(shared, shared.rules(), "ItemDoc:open-item")]
    assert found == [("rules/closed", "ItemDoc:open-item")]
    assert row_findings(shared, shared.rules(), "ItemDoc:done-item") == []
    assert row_findings(shared, shared.rules(), "NoteDoc:open-note") == []


def test_the_owners_on_write_rule_rejects_a_write_where_the_model_is_inherited(world: World) -> None:
    world.rule(world.pkg, {**CLOSED, "moment": "on_write"})
    with pytest.raises(SLDBRuleViolationError):
        world.doc(world.repo, "ItemDoc", "open-item", {"title": "open", "status": "open"})
    world.doc(world.repo, "ItemDoc", "done-item", {"title": "done", "status": "closed"})
    world.doc(world.repo, "NoteDoc", "open-note", {"title": "note", "status": "open"})
