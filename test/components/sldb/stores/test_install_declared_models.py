"""A package declares a model as data (`declared_models`): the install generates it over the
base the package registers, registers it, and seeds its documents, with no Python of its own."""

from __future__ import annotations

import pytest

import sldb.api as api
from sldb.stores.store_declaration import load_declaration
from test_install_package import MODULE, declaration, project  # noqa: F401  (fixture)

UI_TASK = {"name": "UiTaskDoc", "base": "TaskDoc", "fields": [{"name": "screen", "type": "str", "description": "The screen it changes."}]}
SEED = {"path": "tasks/ui-one.md", "document": {"model": "UiTaskDoc", "name": "ui-one", "payload": {"title": "One", "status": "open", "screen": "Board"}}}


def _with_ui_task():
    return declaration(models=[f"{MODULE}:NoteDoc", f"{MODULE}:ScreenDoc", f"{MODULE}:TaskDoc"], declared_models=[UI_TASK], seeds=[SEED])


def test_a_declared_model_is_generated_over_its_base_registered_and_seeded(project):
    root, _notation = project
    assert "UiTaskDoc" in api.install_package(root, _with_ui_task(), apply=False).models_added
    report = api.install_package(root, _with_ui_task())
    store = root / ".sldb"
    assert "UiTaskDoc" in report.models_added
    assert {m.name for m in api.registered_models(store)} >= {"TaskDoc", "UiTaskDoc"}
    assert any(m["name"] == "UiTaskDoc" for m in load_declaration(store).models)
    assert api.doc_exists(store, "ui-one")
    assert "Board" in (root / "tasks" / "ui-one.md").read_text(encoding="utf-8")


def test_a_second_install_of_a_declared_model_changes_nothing(project):
    root, _notation = project
    api.install_package(root, _with_ui_task())
    report = api.install_package(root, _with_ui_task())
    assert "UiTaskDoc" in report.models_present and report.models_added == []


def test_a_declared_model_named_like_a_referenced_one_is_refused():
    with pytest.raises(ValueError, match="declares a model twice"):
        declaration(models=[f"{MODULE}:TaskDoc"], declared_models=[{**UI_TASK, "name": "TaskDoc"}])


STRICT_BASE = '''from pydantic import Field, field_validator, model_validator
from sldb.models.structured_doc import StructuredNLDoc


class StrictTaskDoc(StructuredNLDoc):
    __template__ = "# ⸢rev•title⸥"
    title: str = Field(description="Title.")
    evidence: list[str] = Field(default_factory=list, description="From a closed vocabulary.")

    @field_validator("evidence")
    @classmethod
    def _closed(cls, value):
        bad = [v for v in value if v not in ("tests", "commit")]
        if bad:
            raise ValueError(f"{bad} not in the closed vocabulary")
        return value

    status: str = Field(default="open", description="Status.")
    history: list[str] = Field(default_factory=list, description="Past statuses.")

    @model_validator(mode="after")
    def _lifecycle(self):
        if any(step not in ("open", "done") for step in self.history):
            raise ValueError("lifecycle is inconsistent")
        return self
'''


def test_a_declared_model_extends_a_base_whose_validators_refuse_made_up_values(project):
    """An inherited field with a default that the base validates is checked with its default."""
    root, _notation = project
    (root / "sldb_strict_base.py").write_text(STRICT_BASE, encoding="utf-8")
    declared = {"name": "StrictCodeDoc", "base": "StrictTaskDoc", "fields": [{"name": "kind", "type": "str", "description": "Kind."}]}
    report = api.install_package(root, declaration(models=["sldb_strict_base:StrictTaskDoc"], declared_models=[declared], seeds=[]))
    assert "StrictCodeDoc" in report.models_added


def test_a_declared_example_gives_the_values_a_base_requires(project):
    """A required field the base validates (a lifecycle status) takes the declaration's example."""
    root, _notation = project
    (root / "sldb_lifecycle_base.py").write_text(STRICT_BASE.replace('__template__ = "# ⸢rev•title⸥"', '__template__ = "---\\nstatus: ⸢rev•status⸥\\n---\\n\\n# ⸢rev•title⸥"').replace('    status: str = Field(default="open", description="Status.")', '    status: str = Field(description="Status.")').replace(
        'if any(step not in ("open", "done") for step in self.history):', 'if self.status not in ("open", "done"):'), encoding="utf-8")
    declared = {"name": "StrictCodeDoc", "base": "StrictTaskDoc", "fields": [{"name": "kind", "type": "str", "description": "Kind."}]}
    with pytest.raises(Exception, match="lifecycle is inconsistent"):
        api.install_package(root, declaration(models=["sldb_lifecycle_base:StrictTaskDoc"], declared_models=[declared], seeds=[]))
    report = api.install_package(root, declaration(models=["sldb_lifecycle_base:StrictTaskDoc"], declared_models=[{**declared, "example": {"status": "open"}}], seeds=[]))
    assert "StrictCodeDoc" in report.models_added


def test_a_declared_model_extends_another_declared_one_declared_after_it(project):
    root, _notation = project
    refactor = {"name": "UiRefactorDoc", "base": "UiTaskDoc", "fields": [{"name": "goldens", "type": "str", "description": "Goldens."}]}
    report = api.install_package(root, declaration(models=[f"{MODULE}:NoteDoc", f"{MODULE}:ScreenDoc", f"{MODULE}:TaskDoc"], declared_models=[refactor, UI_TASK], seeds=[]))
    assert {"UiTaskDoc", "UiRefactorDoc"} <= set(report.models_added)
    store = root / ".sldb"
    from sldb.stores.schema.model_registry.load_registered_model import load_registered_model
    refactor_type = load_registered_model(store, "UiRefactorDoc", str(root)).model_type
    assert {"screen", "goldens", "status"} <= set(refactor_type.model_fields)


def test_a_declared_model_narrows_a_field_its_declared_base_already_places(project):
    root, _notation = project
    code = {"name": "KindCodeDoc", "base": "TaskDoc", "fields": [{"name": "kind", "type": "str", "enum": ["code", "refactor"], "default": "code", "description": "Kind."}]}
    refactor = {"name": "KindRefactorDoc", "base": "KindCodeDoc", "fields": [{"name": "kind", "type": "str", "enum": ["refactor"], "default": "refactor", "description": "Kind."}]}
    report = api.install_package(root, declaration(models=[f"{MODULE}:TaskDoc"], declared_models=[code, refactor], seeds=[]))
    assert {"KindCodeDoc", "KindRefactorDoc"} <= set(report.models_added)


SCREEN_AS_DATA = {
    "name": "ScreenDoc", "template": "# ⸢rev•title⸥\n\n⸢rev•composition⸥",
    "fields": [{"name": "title", "type": "str", "description": "Screen title."},
               {"name": "composition", "type": "str", "description": "The screen composition, as data."}],
}


def test_a_model_the_package_turned_into_data_is_repointed_and_its_documents_kept(project):
    root, _notation = project
    api.install_package(root, declaration())
    store, screen = root / ".sldb", root / "screens" / "catalog.md"
    before = screen.read_text(encoding="utf-8")
    as_data = declaration(models=[f"{MODULE}:NoteDoc"], declared_models=[SCREEN_AS_DATA])
    planned = api.install_package(root, as_data, apply=False)
    assert planned.models_repointed == ["ScreenDoc"] and "ScreenDoc" not in planned.models_present and planned.changed
    assert api.install_package(root, as_data).models_repointed == ["ScreenDoc"]
    ref = next(m["model_ref"] for m in load_declaration(store).models if m["name"] == "ScreenDoc")
    assert not ref.startswith(MODULE)
    assert api.doc_exists(store, "catalog") and screen.read_text(encoding="utf-8") == before
    again = api.install_package(root, as_data)
    assert again.models_repointed == [] and "ScreenDoc" in again.models_present
