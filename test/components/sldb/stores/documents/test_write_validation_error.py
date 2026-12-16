"""Every document write rejected by validation exits as `sldb.api.SLDBValidationError` only.

The consumer catches that one class however the write was refused: the model's own
validation (a `model_validator`, surfacing as a pydantic `ValidationError`), an
`on_write` rule, the built-in tag-namespace family, or a state-machine lifecycle
change made outside `take_transition`. The original rejection stays inside: as the
`__cause__` of a wrapped pydantic failure, or as `findings`/`details` of a rule
violation. Synthetic stores and packages only.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest
from pydantic import ValidationError as PydanticValidationError

import sldb.api as api
from sldb.stores.declare_store import declare_store
from sldb.stores.store_declaration import load_declaration, save_declaration

MODULE = "sldb_write_validation_error_models"
MODELS = '''from pydantic import Field, model_validator
from sldb.models.structured_doc import StructuredNLDoc


class GuardedDoc(StructuredNLDoc):
    __template__ = "# ⸢rev•title⸥"
    title: str = Field(description="Title.")

    @model_validator(mode="after")
    def _refuse_forbidden(self):
        if self.title == "FORBIDDEN":
            raise ValueError("the model rejects the title FORBIDDEN")
        return self


class Ticket(StructuredNLDoc):
    __state_machine__ = {"state": "state", "states": "State", "history": "history", "initial": "open", "final": "closed"}
    __template__ = "---\\nstate: ⸢rev•state⸥\\nhistory: ⸢rev,list•history⸥\\n---\\n\\n# ⸢rev•title⸥"
    title: str = Field(description="Title.")
    state: str = Field(default="", description="Current state.")
    history: list[str] = Field(default_factory=list, description="Transitions taken.")


class Note(StructuredNLDoc):
    __template__ = "---\\ntags: ⸢rev•tags⸥\\n---\\n\\n# ⸢rev•title⸥"
    title: str = Field(description="Title.")
    tags: list[str] = Field(default_factory=list, description="Tags.")
'''
FORBIDDEN = {"title": "FORBIDDEN"}


class World:
    def __init__(self, base: Path) -> None:
        self.root, self.py = base / "repo", str(base)
        self.root.mkdir()
        self.store = api.init_store(self.root).store_path
        for model in ("GuardedDoc", "Ticket", "Note", "sldb.models.rule_doc:RuleDoc"):
            api.add_model(self.store, f"{MODULE}:{model}" if ":" not in model else model, self.py)
        api.create_document(self.store, "GuardedDoc", "g1.md", {"title": "Allowed"}, "g1", self.py)
        api.create_document(self.store, "Ticket", "t1.md", {"title": "t1"}, "t1", self.py)
        api.create_document(self.store, "Note", "n1.md", {"title": "n1", "tags": ["plain"]}, "n1", self.py)

    def declare_area(self) -> None:
        declaration = load_declaration(self.store)
        declaration.tag_namespaces = [api.TagNamespace(name="area", hierarchical=True)]
        save_declaration(self.store, declaration)


@pytest.fixture
def world(tmp_path: Path) -> World:
    (tmp_path / f"{MODULE}.py").write_text(MODELS, encoding="utf-8")
    sys.modules.pop(MODULE, None)
    sys.path.insert(0, str(tmp_path))
    try:
        yield World(tmp_path)
    finally:
        sys.path.remove(str(tmp_path))
        sys.modules.pop(MODULE, None)


def test_a_pydantic_rejection_on_save_is_only_validation_error(world: World) -> None:
    with pytest.raises(api.SLDBValidationError) as refused:
        api.save_document_payload(world.store, "GuardedDoc", "g1", FORBIDDEN, world.py)
    assert not isinstance(refused.value, PydanticValidationError)
    assert isinstance(refused.value.__cause__, PydanticValidationError)
    assert "the model rejects the title FORBIDDEN" in str(refused.value)
    assert api.extract_document_payload(world.store, world.py, "GuardedDoc/g1")["title"] == "Allowed"


def test_a_pydantic_rejection_on_create_is_only_validation_error(world: World) -> None:
    with pytest.raises(api.SLDBValidationError) as refused:
        api.create_document(world.store, "GuardedDoc", "g2.md", FORBIDDEN, "g2", world.py)
    assert isinstance(refused.value.__cause__, PydanticValidationError)
    assert "FORBIDDEN" in str(refused.value)
    assert not (world.root / "g2.md").exists()


def test_a_pydantic_rejection_inside_a_transaction_is_only_validation_error(world: World) -> None:
    with pytest.raises(api.SLDBValidationError) as refused:
        with api.transaction(world.store, world.py) as tx:
            tx.update("g1", FORBIDDEN)
    assert isinstance(refused.value.__cause__, PydanticValidationError)
    assert api.extract_document_payload(world.store, world.py, "GuardedDoc/g1")["title"] == "Allowed"


def test_an_invalid_file_cannot_be_tracked_as_only_validation_error(world: World) -> None:
    bad = world.root / "bad.md"
    bad.write_text("no heading at all\n", encoding="utf-8")
    with pytest.raises(api.SLDBValidationError) as refused:
        api.track_document_file(world.store, "GuardedDoc", bad, "bad", world.py)
    assert isinstance(refused.value.__cause__, PydanticValidationError)


def test_a_lifecycle_change_outside_a_transition_is_only_validation_error(world: World) -> None:
    payload = api.extract_document_payload(world.store, world.py, "Ticket/t1")
    with pytest.raises(api.SLDBValidationError, match="only by taking a transition"):
        api.save_document_payload(world.store, "Ticket", "t1", {**payload, "state": "done"}, world.py)
    with pytest.raises(api.SLDBValidationError, match="starts with an empty"):
        api.create_document(world.store, "Ticket", "t2.md", {"title": "t2", "state": "done"}, "t2", world.py)


def test_an_on_write_rule_is_validation_error_with_its_findings_inside(world: World) -> None:
    rule = {"title": "blocked", "subject": "model <= GuardedDoc", "condition": 'title = "blocked"', "severity": "error", "moment": "on_write"}
    api.create_document(world.store, "RuleDoc", world.root / "rules" / "blocked.md", rule, "blocked", world.py)
    with pytest.raises(api.SLDBValidationError) as refused:
        api.save_document_payload(world.store, "GuardedDoc", "g1", {"title": "changed"}, world.py)
    assert isinstance(refused.value, api.SLDBRuleViolationError)
    assert [f.code for f in refused.value.findings] == ["rules/blocked"]
    assert refused.value.details["findings"][0]["code"] == "rules/blocked"
    assert api.extract_document_payload(world.store, world.py, "GuardedDoc/g1")["title"] == "Allowed"


def test_an_undeclared_tag_namespace_is_validation_error_with_its_findings_inside(world: World) -> None:
    world.declare_area()
    with pytest.raises(api.SLDBValidationError) as refused:
        api.save_document_payload(world.store, "Note", "n1", {"title": "n1", "tags": ["otro:x"]}, world.py)
    assert isinstance(refused.value, api.SLDBRuleViolationError)
    assert refused.value.findings[0].code == "rules/builtin:tag_namespace:otro"
    assert api.edge_node(world.store, "Note:n1").payload["tags"] == ["plain"]
