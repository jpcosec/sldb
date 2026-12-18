"""`sldb.api.install_package`: a package's declaration installed into a store, said in the report.

The contract of `docs/architecture/packages.md`: a new store ends up with the package's
models, predicates, folders, seed documents (a welcome note and a screen composition,
tracked like any authored document) and notation, using only the install; a second
install changes nothing and says so; a changed seed is an update; a model the store
already declares under another reference refuses the install writing nothing.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest
import yaml

import sldb.api as api
from sldb.stores.packages.declaration_source import resolve_declaration
from sldb.stores.packages.discovery import discover_packages, normalize_plugin
from sldb.core.exceptions import SLDBRuleViolationError
from sldb.stores.store_declaration import load_declaration
from sldb.cli.main import main as cli_main

MODULE = "sldb_package_test_models"
MODELS_SOURCE = '''from pydantic import Field
from sldb.models.structured_doc import StructuredNLDoc


class NoteDoc(StructuredNLDoc):
    __template__ = """# ⸢rev•title⸥

## Body

⸢rev•body⸥
""".strip()
    title: str = Field(description="Title.")
    body: str = Field(description="Body.")


class ScreenDoc(StructuredNLDoc):
    __template__ = """# ⸢rev•title⸥

⸢rev•composition⸥
""".strip()
    title: str = Field(description="Screen title.")
    composition: str = Field(description="The screen composition, as data.")


class TaskDoc(StructuredNLDoc):
    __template__ = """---
status: ⸢rev•status⸥
---

# ⸢rev•title⸥
""".strip()
    title: str = Field(description="Title.")
    status: str = Field(default="", description="Status.")
'''
NOTATION = {
    "name": "pkg-demo", "title": "Pkg demo", "diagram_type": "component",
    "layout": {"kind": "graph", "direction": "TB"},
    "glyphs": [{"id": "box", "model": "SpecNodeDoc", "shape": "class-box", "label": "{title}"}],
    "links": [{"id": "link", "relation": "*", "label": "{relation_type}"}],
}


def declaration(**overrides):
    """The package's declaration, before validation."""
    data = {
        "name": "demo_pkg",
        "models": [f"{MODULE}:NoteDoc", f"{MODULE}:ScreenDoc"],
        "predicates": {"owns": {"axis": "possessive", "description": "The owner holds the item."}},
        "folders": ["notes"],
        "seeds": [
            {"path": "notes/welcome.md", "document": {"model": "NoteDoc", "name": "welcome", "payload": {"title": "Welcome", "body": "Start here."}}},
            {"path": "screens/catalog.md", "document": {"model": "ScreenDoc", "name": "catalog", "payload": {"title": "Catalog", "composition": "grid: notes"}}},
            {"path": "notes/guide.txt", "mode": "managed", "text": "v1\n"},
        ],
    }
    data.update(overrides)
    return api.PackageDeclaration.model_validate(data)


@pytest.fixture
def project(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    """A bare project directory (no store) holding the package's model module."""
    root = tmp_path / "repo"
    root.mkdir()
    (root / f"{MODULE}.py").write_text(MODELS_SOURCE, encoding="utf-8")
    monkeypatch.syspath_prepend(str(root))
    notation = root / "pkg-demo.yml"
    notation.write_text(yaml.safe_dump(NOTATION, allow_unicode=True), encoding="utf-8")
    yield root, notation
    sys.modules.pop(MODULE, None)


def test_installing_into_a_new_store_registers_models_predicates_and_seeds(project):
    root, _notation = project
    report = api.install_package(root, declaration())
    assert report.package == "demo_pkg" and report.applied and report.changed
    assert report.models_added == ["NoteDoc", "ScreenDoc"] and report.models_present == []
    assert report.predicates_added == ["owns"] and report.predicates_present == []
    assert set(report.seeds_added) == {"notes", "notes/welcome.md", "screens/catalog.md", "notes/guide.txt"}
    store = root / ".sldb"
    assert {m.name for m in api.registered_models(store)} >= {"NoteDoc", "ScreenDoc"}
    declared = load_declaration(store)
    assert declared.predicates["owns"]["axis"] == "possessive"
    assert api.doc_exists(store, "welcome") and api.doc_exists(store, "catalog")
    assert "grid: notes" in (root / "screens" / "catalog.md").read_text(encoding="utf-8")


def test_a_second_install_changes_nothing_and_reports_everything_present(project):
    root, _notation = project
    api.install_package(root, declaration())
    report = api.install_package(root, declaration())
    assert report.changed is False
    assert report.models_present == ["NoteDoc", "ScreenDoc"] and report.models_added == []
    assert report.predicates_present == ["owns"]
    assert set(report.seeds_present) == {"notes", "notes/welcome.md", "screens/catalog.md", "notes/guide.txt"}
    assert report.seeds_added == [] and report.seeds_updated == []


def test_the_install_seeds_the_builtin_relation_types_without_the_package_declaring_them(project):
    root, _notation = project
    report = api.install_package(root, declaration())
    store = root / ".sldb"
    assert {"links_to", "has_model"} <= set(report.relation_types_seeded)
    assert {m.name for m in api.registered_models(store)} >= {"RelationTypeDoc", "RelationDoc"}
    assert "links_to" not in load_declaration(store).predicates  # sldb's own, never the package's
    again = api.install_package(root, declaration())
    assert again.relation_types_seeded == [] and not again.changed


def test_a_changed_seed_is_an_update_and_the_managed_file_is_rewritten(project):
    root, _notation = project
    api.install_package(root, declaration())
    updated = declaration()
    updated.seeds[2] = api.Seed.model_validate({"path": "notes/guide.txt", "mode": "managed", "text": "v2\n"})
    report = api.install_package(root, updated)
    assert report.seeds_updated == ["notes/guide.txt"] and report.changed
    assert (root / "notes" / "guide.txt").read_text(encoding="utf-8") == "v2\n"


def test_a_model_declared_under_another_ref_refuses_and_writes_nothing(project):
    root, _notation = project
    api.install_package(root, declaration())
    before = (root / ".sldb" / "store.yaml").read_bytes()
    clash = declaration(models=[f"{MODULE}:NoteDoc", "elsewhere:ScreenDoc"])
    clash = api.PackageDeclaration.model_validate({**clash.model_dump(), "models": [f"{MODULE}:NoteDoc", "elsewhere:ScreenDoc"]})
    with pytest.raises(ValueError, match="ScreenDoc.*already declared"):
        api.install_package(root, clash)
    assert (root / ".sldb" / "store.yaml").read_bytes() == before


def test_without_apply_nothing_is_written_not_even_the_store(project):
    root, _notation = project
    report = api.install_package(root, declaration(), apply=False)
    assert report.applied is False and report.changed is True
    assert report.models_added == ["NoteDoc", "ScreenDoc"]
    assert not (root / ".sldb").exists()


def test_the_install_synchronizes_the_declared_notations(project):
    root, notation = project
    report = api.install_package(root, declaration(notations=[str(notation)]))
    assert report.notations_synced == ["NotationDoc:pkg-demo"]  # `sync_notation`'s own ref for the report
    assert api.doc_exists(root / ".sldb", "pkg-demo")


def test_a_bad_declaration_is_refused_naming_the_key():
    with pytest.raises(Exception, match="modles"):
        api.PackageDeclaration.model_validate({"name": "x", "modles": []})
    with pytest.raises(ValueError, match="module:Class"):
        api.PackageDeclaration.model_validate({"name": "x", "models": ["just-a-name"]})


def test_discovery_normalizes_dict_callable_and_declaration_plugins():
    def register(server, context):
        return None

    from_plugin = normalize_plugin("demo", {"mcp_extension": register, "declaration": {"models": []}})
    assert from_plugin.mcp_extension is register and from_plugin.declaration.name == "demo"
    assert normalize_plugin("bare", register).mcp_extension is register

    class FakeEP:
        name = "demo"

        def load(self):
            return {"declaration": {"name": "demo", "models": []}}

    assert [p.name for p in discover_packages([FakeEP()])] == ["demo"]
    with pytest.raises(ValueError, match="neither"):
        normalize_plugin("empty", {})


def test_resolve_declaration_from_a_data_file(project, tmp_path: Path):
    root, _notation = project
    path = tmp_path / "demo.yaml"
    path.write_text(yaml.safe_dump({"models": [], "folders": ["x"]}), encoding="utf-8")
    assert resolve_declaration(str(path)).name == "demo"
    assert resolve_declaration(str(path)).folders == ["x"]


def test_the_cli_installs_and_reports(project, capsys):
    root, _notation = project
    spec_file = root / "demo_pkg.yaml"
    spec_file.write_text(yaml.safe_dump(declaration().model_dump(exclude_none=True), allow_unicode=True), encoding="utf-8")
    assert cli_main(["stores", "install-package", str(spec_file), "--store", str(root), "--format", "json"]) == 0
    pending = json.loads(capsys.readouterr().out)
    assert pending["applied"] is False and pending["models_added"] == ["NoteDoc", "ScreenDoc"]
    assert not (root / ".sldb").exists()
    assert cli_main(["stores", "install-package", str(spec_file), "--store", str(root), "--apply"]) == 0
    assert capsys.readouterr().out.startswith("installed demo_pkg:")
    assert cli_main(["stores", "install-package", str(spec_file), "--store", str(root), "--apply"]) == 0
    assert "models added: 0" in capsys.readouterr().out
    assert api.doc_exists(root / ".sldb", "welcome")


def _rule_declaration():
    """A package that seeds an `on_write` rule over its tasks, without declaring `RuleDoc`."""
    rule = {"title": "closed", "subject": "model <= TaskDoc", "condition": 'status = "closed"',
            "severity": "error", "moment": "on_write", "message": "must be closed"}
    return declaration(
        models=[f"{MODULE}:NoteDoc", f"{MODULE}:TaskDoc"],
        seeds=[
            {"path": "tasks/t1.md", "document": {"model": "TaskDoc", "name": "t1", "payload": {"title": "t1", "status": "open"}}},
            {"path": "rules/closed.md", "document": {"model": "RuleDoc", "name": "closed", "payload": rule}},
        ],
    )


def test_a_package_that_seeds_a_rule_registers_ruledoc_and_the_rule_runs_on_write(project):
    root, _notation = project
    pending = api.install_package(root, _rule_declaration(), apply=False)
    assert "RuleDoc" in pending.models_added and pending.changed
    assert not (root / ".sldb").exists()
    report = api.install_package(root, _rule_declaration())
    store = root / ".sldb"
    assert "RuleDoc" in report.models_added and "RuleDoc" in {m.name for m in api.registered_models(store)}
    assert api.doc_exists(store, "closed") and api.doc_exists(store, "t1")
    with pytest.raises(SLDBRuleViolationError, match="rules/closed"):
        api.save_document_payload(store, "TaskDoc", "t1", {"title": "t1", "status": "review"}, str(root))
    assert api.edge_node(store, "TaskDoc:t1").payload["status"] == "open"  # nothing was written
    api.save_document_payload(store, "TaskDoc", "t1", {"title": "t1", "status": "closed"}, str(root))
    again = api.install_package(root, _rule_declaration())
    assert again.changed is False and "RuleDoc" in again.models_present and again.models_added == []


def test_the_install_merges_includes_and_tag_declarations_in_one_call(project):
    root, _notation = project
    extra = root / "extras" / "extra.md"
    extra.parent.mkdir()
    extra.write_text("# Extra\n\n## Body\n\nHello.\n", encoding="utf-8")
    declared = declaration(
        includes=[{"model": "NoteDoc", "glob": "extras/*.md"}],
        tag_namespaces=[{"name": "kind", "hierarchical": False}],
        tag_models=["NoteDoc"],
    )
    report = api.install_package(root, declared)
    store = root / ".sldb"
    assert report.includes_added == ["NoteDoc:extras/*.md"]
    assert report.tag_namespaces_added == ["kind"] and report.tag_models_added == ["NoteDoc"]
    stored = load_declaration(store)
    assert {"model": "NoteDoc", "glob": "extras/*.md"} in stored.include
    assert [n.name for n in stored.tag_namespaces] == ["kind"] and stored.tag_models == ["NoteDoc"]
    assert api.doc_exists(store, "extra")  # the build applied the include in the same call
    again = api.install_package(root, declared)
    assert again.changed is False
    assert again.includes_present == ["NoteDoc:extras/*.md"]
    assert again.tag_namespaces_present == ["kind"] and again.tag_models_present == ["NoteDoc"]


def test_a_tag_namespace_redeclared_differently_refuses_and_writes_nothing(project):
    root, _notation = project
    declared = declaration(tag_namespaces=[{"name": "kind", "hierarchical": False}])
    api.install_package(root, declared)
    before = (root / ".sldb" / "store.yaml").read_bytes()
    clash = declaration(tag_namespaces=[{"name": "kind", "hierarchical": True}])
    with pytest.raises(ValueError, match="tag namespace 'kind'.*already declared differently"):
        api.install_package(root, clash)
    assert (root / ".sldb" / "store.yaml").read_bytes() == before


def test_a_seed_whose_document_is_tracked_at_another_path_conflicts_and_writes_nothing(project):
    root, _notation = project
    api.install_package(root, declaration())
    moved = root / "notes" / "moved.md"
    (root / "notes" / "welcome.md").rename(moved)
    api.untrack_document(root / ".sldb", "welcome")
    api.track_document_file(root / ".sldb", "NoteDoc", moved, "welcome", pythonpath=str(root))
    report = api.install_package(root, declaration())
    assert "notes/welcome.md" in report.seeds_conflicts and not (root / "notes" / "welcome.md").exists()


def test_untracking_a_seeded_document_drops_its_seed_from_the_declaration(project):
    """`docs untrack` of a seeded document drops its seed too: kept, the next build would plant
    and track it again under a name the file may already hold."""
    from sldb.stores.store_declaration import load_declaration

    root, _notation = project
    api.install_package(root, declaration())
    api.untrack_document(root / ".sldb", "welcome")
    seeds = [seed.path for seed in load_declaration(root / ".sldb").seeds]
    assert "notes/welcome.md" not in seeds and "screens/catalog.md" in seeds
    assert api.build_store(root / ".sldb")["tracked"] == [] and not api.doc_exists(root / ".sldb", "welcome")
