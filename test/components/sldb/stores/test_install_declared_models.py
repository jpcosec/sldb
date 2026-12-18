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
