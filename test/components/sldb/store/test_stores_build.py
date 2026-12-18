"""`stores declare` / `stores build`: the derived store comes back from what the store declares."""
from __future__ import annotations

import os
import shutil
import subprocess
import sys

import hashlib
import json

import pytest
import yaml

from sldb.api import Seed
from sldb.api import build_store as api_build_store
from sldb.api import prune_missing_includes
from sldb.stores.apply_declaration import undeclared
from sldb.stores.declare_store import declare_store
from sldb.stores.declared_includes import tracked_rows
from sldb.stores.store_declaration import load_declaration, save_declaration
from sldb.cli import main as cli_main
from sldb.cli.commands.stores_build import build_store
from sldb.cli.commands.stores_build_check import check_build
from sldb.store.io import invalidate_index_cache, load_store_index, save_store_index

from .test_semantic_export import _build_tracked_store


@pytest.fixture(autouse=True)
def _forget_the_tmp_model_package():
    yield
    for name in [m for m in sys.modules if m == "tmpdocs" or m.startswith("tmpdocs.")]:
        del sys.modules[name]


def _declared(tmp_path, capsys):
    store, root = _build_tracked_store(tmp_path, capsys)
    save_declaration(store, declare_store(store, root))
    return store, root


def test_the_declaration_names_what_is_tracked_and_nothing_else(tmp_path, capsys):
    store, root = _declared(tmp_path, capsys)
    declaration = load_declaration(store)
    assert [m["name"] for m in declaration.models] == ["TaskDoc"]
    assert declaration.include == [{"model": "TaskDoc", "paths": ["task.md"]}]
    assert undeclared(store, root, declaration) == []


def test_a_store_rebuilt_from_its_declaration_tracks_the_same(tmp_path, capsys):
    store, root = _declared(tmp_path, capsys)
    before = tracked_rows(store, root)
    for derived in (store / "core", store.parent / ".sldb_cache"):
        shutil.rmtree(derived, ignore_errors=True)
    invalidate_index_cache()
    report = build_store(store, root)
    assert report["models"] == ["TaskDoc"] and report["tracked"] == ["task.md"]
    assert tracked_rows(store, root) == before
    assert cli_main(["stores", "check", "--store", str(store), "--quiet"]) == 0


EMPTY_SCAFFOLD = {"created": [], "rewritten": [], "present": [], "conflicts": []}
REPORT_KEYS = ["links", "models", "predicates_changed", "tracked", "generated", "undeclared", "missing", "pruned", "links_missing", "models_missing", "scaffold", "include_conflicts", "rule_errors"]


def test_building_a_current_store_changes_nothing(tmp_path, capsys):
    store, root = _declared(tmp_path, capsys)
    report = build_store(store, root)
    assert report["links"] == report["models"] == report["tracked"] == report["undeclared"] == []
    assert report["predicates_changed"] is False


def test_a_declaration_without_predicates_keeps_sldbs_own_and_drops_an_undeclared_one(tmp_path, capsys):
    """sldb's predicates (init's and the builtin relations') are not declared: a store.yaml that
    names no predicate keeps them; a predicate the store has and nothing declares goes."""
    from sldb.store.models import PredicateEntry

    store, root = _declared(tmp_path, capsys)
    save_declaration(store, load_declaration(store).model_copy(update={"predicates": {}}))
    index = load_store_index(store)
    own = [entry.name for entry in index.predicates]
    assert own
    save_store_index(store, index.model_copy(update={"predicates": [*index.predicates, PredicateEntry(name="mine", axis="WHAT", description="")]}))

    assert build_store(store, root)["predicates_changed"] is True
    assert [entry.name for entry in load_store_index(store).predicates] == own
    assert build_store(store, root)["predicates_changed"] is False


def test_the_build_report_is_the_golden_one_plus_an_empty_scaffold_section(tmp_path, capsys):
    """A declaration without folders or seeds builds as before; the report only gains `scaffold`."""
    store, root = _declared(tmp_path, capsys)
    report = build_store(store, root)
    assert list(report) == REPORT_KEYS
    assert report == {"links": [], "models": [], "predicates_changed": False, "tracked": [], "generated": [], "undeclared": [], "missing": [], "pruned": [], "links_missing": [], "models_missing": [], "scaffold": EMPTY_SCAFFOLD, "include_conflicts": [], "rule_errors": []}
    capsys.readouterr()
    assert cli_main(["stores", "build", "--store", str(store), "--format", "json"]) == 0
    printed = json.loads(capsys.readouterr().out)
    assert list(printed) == REPORT_KEYS and printed["scaffold"] == EMPTY_SCAFFOLD
    assert cli_main(["stores", "build", "--store", str(store)]) == 0
    assert capsys.readouterr().out.strip() == "built: links: 0, models: 0, tracked: 0, generated: 0, undeclared: 0, missing: 0, pruned: 0"


def test_a_declaration_without_scaffold_keys_is_written_as_before(tmp_path, capsys):
    store, root = _declared(tmp_path, capsys)
    written = yaml.safe_load((store / "store.yaml").read_text(encoding="utf-8"))
    assert "folders" not in written and "seeds" not in written
    declaration = load_declaration(store)
    declaration.folders, declaration.seeds = ["inbox"], [Seed(path="inbox/.keep", text="keep")]
    save_declaration(store, declaration)
    written = yaml.safe_load((store / "store.yaml").read_text(encoding="utf-8"))
    assert written["folders"] == ["inbox"] and written["seeds"] == [{"path": "inbox/.keep", "mode": "if_missing", "text": "keep"}]


def test_build_applies_the_declaration_and_then_scaffolds(tmp_path, capsys):
    store, root = _declared(tmp_path, capsys)
    declaration = load_declaration(store)
    declaration.folders, declaration.seeds = ["inbox"], [Seed(path="inbox/.keep", text="keep"), Seed(path="NOTES.md", mode="managed", text="# Notes\n")]
    save_declaration(store, declaration)
    report = api_build_store(store)
    assert list(report) == REPORT_KEYS and report["tracked"] == []
    assert report["scaffold"] == {"created": ["inbox", "inbox/.keep", "NOTES.md"], "rewritten": [], "present": [], "conflicts": []}
    assert (root / "inbox" / ".keep").read_bytes() == b"keep"
    (root / "NOTES.md").write_text("edited", encoding="utf-8")
    assert build_store(store, root)["scaffold"] == {"created": [], "rewritten": ["NOTES.md"], "present": ["inbox", "inbox/.keep"], "conflicts": []}
    assert (root / "NOTES.md").read_text(encoding="utf-8") == "# Notes\n"


def test_build_without_apply_writes_nothing_and_says_what_is_pending(tmp_path, capsys):
    store, root = _declared(tmp_path, capsys)
    declaration = load_declaration(store)
    declaration.folders = ["inbox"]
    declaration.include[0]["paths"].append("gone.md")
    save_declaration(store, declaration)
    before = {p: hashlib.sha256(p.read_bytes()).hexdigest() for p in root.rglob("*") if p.is_file()}
    report = api_build_store(store, apply=False)
    assert report == {"links": [], "models": [], "predicates_changed": False, "tracked": [], "generated": [], "undeclared": [], "missing": ["gone.md"], "pruned": ["gone.md"], "links_missing": [], "models_missing": [], "scaffold": {"created": ["inbox"], "rewritten": [], "present": [], "conflicts": []}, "include_conflicts": [], "rule_errors": []}
    assert {p: hashlib.sha256(p.read_bytes()).hexdigest() for p in root.rglob("*") if p.is_file()} == before


def test_build_runs_the_generators_the_caller_hands_in(tmp_path, capsys):
    store, root = _declared(tmp_path, capsys)
    seen = []
    report = api_build_store(store, generate=lambda s, r, d: seen.append((s, r)) or ["noop"])
    assert report["generated"] == ["noop"] and seen == [(store.resolve(), root.resolve())]


def test_a_tracked_document_no_rule_names_is_reported(tmp_path, capsys):
    store, root = _declared(tmp_path, capsys)
    declaration = load_declaration(store)
    declaration.include = []
    assert undeclared(store, root, declaration) == ["task.md"]


def test_the_check_rebuilds_a_scratch_copy_and_compares(tmp_path, capsys):
    project = tmp_path / "project"
    project.mkdir()
    store, root = _declared(project, capsys)
    (root / ".gitignore").write_text(".sldb_cache/\n", encoding="utf-8")
    subprocess.run(["git", "init", "-q"], cwd=root, check=True)
    report = check_build(store, root, tmp_path / "scratch")
    assert report == {"ok": True, "integrity_exit": 0, "undeclared": [], "missing": [], "pruned": [], "differences": [], "errors": [], "alerts": []}
    assert yaml.safe_load((store / "store.yaml").read_text(encoding="utf-8"))["include"]


def test_build_finds_a_store_that_is_only_declared(tmp_path, capsys, monkeypatch):
    """A fresh clone has `.sldb/store.yaml` and no index: the usual discovery, which looks for
    the index, missed it and fell back to the global store."""
    store, root = _declared(tmp_path, capsys)
    for derived in (store / "core", store.parent / ".sldb_cache"):
        shutil.rmtree(derived, ignore_errors=True)
    invalidate_index_cache()
    monkeypatch.chdir(root)
    assert cli_main(["stores", "build"]) == 0
    assert cli_main(["stores", "check", "--store", str(store), "--quiet"]) == 0


def test_a_model_outside_the_project_is_declared_by_reference_only(tmp_path, capsys):
    """deskops and spec2viz register sldb's relation models from the installed package: their
    absolute path would pin the declaration to one checkout."""
    from sldb.api import add_model

    store, root = _build_tracked_store(tmp_path, capsys)
    add_model(store, "sldb.models.relation_doc:RelationDoc")
    models = {m["name"]: m for m in declare_store(store, root).models}
    assert models["RelationDoc"] == {"name": "RelationDoc", "model_ref": "sldb.models.relation_doc:RelationDoc"}
    assert models["TaskDoc"]["path"] == "tmpdocs/models.py"


def test_a_glob_with_a_name_prefix_tracks_each_match_under_the_prefixed_stem(tmp_path, capsys):
    """Two folders whose files share stems (a drawer item and the task authored from it) are
    tracked under one model without clashing: the glob of one of them names with a prefix."""
    store, root = _declared(tmp_path, capsys)
    (root / "drawer").mkdir()
    (root / "drawer" / "task.md").write_text("# Later\n\n## Overview\n\nBody\n", encoding="utf-8")
    declaration = load_declaration(store)
    save_declaration(store, declaration.model_copy(update={"include": [*declaration.include, {"model": "TaskDoc", "glob": "drawer/*.md", "name_prefix": "drawer-"}]}))

    report = build_store(store, root)
    assert report["tracked"] == ["drawer/task.md"] and report["include_conflicts"] == []
    assert {(row[0], row[2]) for row in tracked_rows(store, root)} >= {("TaskDoc", "task"), ("TaskDoc", "drawer-task")}
    assert build_store(store, root)["tracked"] == []
    assert not [rule for rule in declare_store(store, root).include if "drawer/task.md" in str(rule.get("paths", []))]


def test_a_folder_with_one_tracked_file_is_listed_not_globbed(tmp_path, capsys):
    store, root = _build_tracked_store(tmp_path, capsys)
    (root / "boards").mkdir()
    (root / "boards" / "board.md").write_text("# Board\n\n## Overview\n\nBody\n", encoding="utf-8")
    assert cli_main(["docs", "track", str(root / "boards" / "board.md"), "--model", "TaskDoc", "--store", str(store), "--pythonpath", str(root)]) == 0
    rules = [r for r in declare_store(store, root).include if "boards/board.md" in str(r)]
    # init writes store.yaml (2026-12-07): the path joins the model's path list `docs track` kept current
    assert len(rules) == 1 and rules[0]["model"] == "TaskDoc" and "boards/board.md" in rules[0]["paths"] and "glob" not in rules[0]


def test_untracking_a_document_takes_it_out_of_the_declaration(tmp_path, capsys):
    """deskops retire untracks a note; the declaration kept listing it, so a clean clone
    could not rebuild (CI run 39274588896)."""
    store, root = _declared(tmp_path, capsys)
    assert cli_main(["docs", "untrack", "task", "--store", str(store)]) == 0
    assert load_declaration(store).include == []


def test_tracking_a_document_no_rule_covers_adds_it_to_the_declaration(tmp_path, capsys):
    store, root = _declared(tmp_path, capsys)
    (root / "second.md").write_text("# Beta\n\n## Overview\n\nMore\n", encoding="utf-8")
    assert cli_main(["docs", "track", str(root / "second.md"), "--model", "TaskDoc", "--store", str(store), "--pythonpath", str(root)]) == 0
    assert load_declaration(store).include == [{"model": "TaskDoc", "paths": ["task.md", "second.md"]}]
    assert undeclared(store, root, load_declaration(store)) == []


def test_a_declared_file_that_is_gone_is_reported_not_raised(tmp_path, capsys):
    """The clean-clone failure: the declaration names a file git no longer has."""
    project = tmp_path / "project"
    project.mkdir()
    store, root = _declared(project, capsys)
    declaration = load_declaration(store)
    declaration.include[0]["paths"].append("gone.md")
    save_declaration(store, declaration)
    (root / ".gitignore").write_text(".sldb_cache/\n", encoding="utf-8")
    subprocess.run(["git", "init", "-q"], cwd=root, check=True)
    report = check_build(store, root, tmp_path / "scratch")
    assert report["ok"] is False and report["missing"] == [] and report["pruned"] == ["gone.md"]
    assert report["integrity_exit"] == 0
    assert "gone.md" in load_declaration(store).include[0]["paths"]  # the check prunes only its scratch copy


def test_prune_missing_takes_gone_paths_out_of_the_declaration_and_nothing_else(tmp_path, capsys):
    """A file deleted outside sldb is in no index (`docs untrack` cannot find it), so only the
    declaration names it: prune drops just that entry (and a rule left empty), report-only by
    default, and a rebuilt store then reports no `missing`."""
    store, root = _declared(tmp_path, capsys)
    declaration = load_declaration(store)
    declaration.include[0]["paths"].append("gone.md")
    declaration.include.append({"model": "TaskDoc", "paths": [{"path": "also-gone.md", "name": "also-gone"}]})
    declaration.include.append({"model": "TaskDoc", "glob": "drawer/*.md"})
    save_declaration(store, declaration)
    before = load_declaration(store)

    assert prune_missing_includes(store) == {"pruned": ["also-gone.md", "gone.md"], "applied": False}
    assert load_declaration(store) == before
    capsys.readouterr()
    assert cli_main(["stores", "prune-missing", "--store", str(store), "--format", "json"]) == 0
    assert json.loads(capsys.readouterr().out) == {"pruned": ["also-gone.md", "gone.md"], "applied": False}

    assert prune_missing_includes(store, apply=True) == {"pruned": ["also-gone.md", "gone.md"], "applied": True}
    after = load_declaration(store)
    assert after.include == [{"model": "TaskDoc", "paths": ["task.md"]}, {"model": "TaskDoc", "glob": "drawer/*.md"}]
    assert after.models == before.models and after.links == before.links and after.predicates == before.predicates
    assert prune_missing_includes(store, apply=True) == {"pruned": [], "applied": True}
    assert api_build_store(store, apply=False)["missing"] == []


def test_build_prunes_a_registered_document_whose_file_was_deleted_outside_sldb(tmp_path, capsys):
    """A closeout in another checkout deletes the file; the next build drops the row from
    the index and the path from `include.paths`, names it in `pruned`, and deletes nothing
    from disk (the file is already gone and is not recreated)."""
    store, root = _declared(tmp_path, capsys)
    (root / "task.md").unlink()
    report = api_build_store(store)
    assert report["pruned"] == ["task.md"] and report["missing"] == []
    assert tracked_rows(store, root) == []
    assert load_declaration(store).include == []
    assert not (root / "task.md").exists()
    assert "task.md" in json.dumps(report)
    again = api_build_store(store)
    assert again["pruned"] == [] and tracked_rows(store, root) == []


def test_build_prunes_a_glob_tracked_document_whose_file_is_gone_and_keeps_the_rule(tmp_path, capsys):
    """A document tracked through a glob is registered too: losing its file untracks it,
    while the glob rule (which names no path) stays in the declaration."""
    store, root = _declared(tmp_path, capsys)
    declaration = load_declaration(store)
    save_declaration(store, declaration.model_copy(update={"include": [{"model": "TaskDoc", "glob": "*.md"}]}))
    (root / "task.md").unlink()
    report = api_build_store(store)
    assert report["pruned"] == ["task.md"] and tracked_rows(store, root) == []
    assert load_declaration(store).include == [{"model": "TaskDoc", "glob": "*.md"}]


def test_a_document_outside_the_project_does_not_break_the_declaration(tmp_path, capsys):
    """spec2viz synced a repo spec into a tmp store: create_document raised pathlib's raw
    ValueError from the declaration sync. A file outside the project cannot be declared."""
    from sldb.api import create_document

    (tmp_path / "project").mkdir()
    store, root = _declared(tmp_path / "project", capsys)
    outside = tmp_path / "elsewhere" / "far.md"
    create_document(store, "TaskDoc", outside, {"title": "Far", "body": "Away"}, pythonpath=str(root))
    assert load_declaration(store).include == [{"model": "TaskDoc", "paths": ["task.md"]}]


def test_the_check_reaches_a_link_that_climbs_more_than_one_level(tmp_path, capsys):
    """Governance links deskops through `../../../...`: a copy one level under the scratch
    resolved that link outside it (Permission denied on /tmp's parent, or a symlink left there)."""
    project = tmp_path / "a" / "b" / "project"
    project.mkdir(parents=True)
    store, root = _declared(project, capsys)
    owner = tmp_path / "owner"
    owner.mkdir()
    assert cli_main(["stores", "init", "--path", str(owner)]) == 0
    assert cli_main(["stores", "add", os.path.relpath(owner / ".sldb"), "--name", "owner", "--store", str(store)]) == 0
    save_declaration(store, declare_store(store, root))
    assert load_declaration(store).links[0]["path"] == "../../../owner/.sldb"
    (root / ".gitignore").write_text(".sldb_cache/\n", encoding="utf-8")
    subprocess.run(["git", "init", "-q"], cwd=root, check=True)
    assert check_build(store, root, tmp_path / "scratch")["ok"]
    assert not (tmp_path.parent / "owner").exists()


def _linked_then_removed(tmp_path, capsys):
    """A project whose declaration links a sibling store that is then gone (a CI runner
    checks out one repository, not its siblings)."""
    project = tmp_path / "project"
    project.mkdir()
    store, root = _declared(project, capsys)
    sibling = tmp_path / "sibling"
    sibling.mkdir()
    assert cli_main(["stores", "init", "--path", str(sibling)]) == 0
    assert cli_main(["stores", "add", os.path.relpath(sibling / ".sldb"), "--name", "sibling", "--store", str(store)]) == 0
    save_declaration(store, declare_store(store, root))
    shutil.rmtree(sibling)
    (root / ".gitignore").write_text(".sldb_cache/\n", encoding="utf-8")
    subprocess.run(["git", "init", "-q"], cwd=root, check=True)
    return store, root


def test_an_absent_linked_store_is_an_alert_naming_the_link_and_its_path_in_the_check(tmp_path, capsys):
    store, root = _linked_then_removed(tmp_path, capsys)
    report = check_build(store, root, tmp_path / "scratch")
    assert report["ok"] and report["errors"] == []
    [absent] = [a for a in report["alerts"] if a["code"] == "build/link-missing"]
    assert absent["subject"] == "sibling" and "../sibling/.sldb" in absent["what"]
    assert cli_main(["stores", "build", "--check", "--store", str(store)]) == 0


def test_an_absent_linked_store_does_not_fail_the_build_and_is_reported(tmp_path, capsys):
    store, root = _linked_then_removed(tmp_path, capsys)
    for derived in (store / "core", store.parent / ".sldb_cache"):
        shutil.rmtree(derived, ignore_errors=True)
    invalidate_index_cache()
    capsys.readouterr()
    assert cli_main(["stores", "build", "--store", str(store)]) == 0
    printed = capsys.readouterr().out
    assert "alert: [build/link-missing] sibling: declared link path ../sibling/.sldb has no store" in printed
    report = build_store(store, root)
    assert report["links_missing"] == [{"name": "sibling", "path": "../sibling/.sldb"}]


def test_a_declared_link_whose_store_is_absent_does_not_block_apply_models_list_or_add(tmp_path, capsys, caplog):
    """A declared inherited model whose origin link is absent is skipped with a named
    warning; the models that do resolve are applied, `stores list` shows the link as
    missing, and `stores add` can repair it (task: un vínculo declarado cuyo destino falta)."""
    import logging

    from sldb.stores.apply_declared_models import apply_models
    from sldb.stores.store_links import store_links
    from sldb.ports.sqlite import forget
    from sldb.store.io import index_db

    project = tmp_path / "project"
    project.mkdir()
    store, root = _declared(project, capsys)
    declaration = load_declaration(store)
    declaration.links = [{"name": "owner", "path": "../owner/.sldb"}]
    declaration.models = [*declaration.models, {"name": "OwnerDoc", "model_ref": "broken_link_owner_models:OwnerDoc", "origin": "owner"}]
    save_declaration(store, declaration)
    forget(index_db.db_path_of(store))
    for derived in (store / "core", store.parent / ".sldb_cache"):
        shutil.rmtree(derived, ignore_errors=True)
    invalidate_index_cache()
    from sldb.stores.index_build import building
    from sldb.stores.store_skeleton import write_empty_store

    capsys.readouterr()
    with caplog.at_level(logging.WARNING), building(store):  # as `build_index` applies the declaration
        write_empty_store(store, built=False)
        invalidate_index_cache()
        assert apply_models(store, root, load_declaration(store)) == ["TaskDoc"]
    assert "build/link-missing" in caplog.text and "OwnerDoc" in caplog.text and "owner" in caplog.text
    assert "OwnerDoc" not in {m.name for m in load_store_index(store).models}

    assert cli_main(["stores", "list", "--store", str(store), "--format", "json"]) == 0
    listed = json.loads(capsys.readouterr().out)
    assert [(s["name"], s["status"]) for s in listed["stores"]] == [("owner", "missing")]

    owner = tmp_path / "owner"
    owner.mkdir()
    (owner / "broken_link_owner_models.py").write_text(
        'from pydantic import Field\nfrom sldb.models.structured_doc import StructuredNLDoc\n\n\nclass OwnerDoc(StructuredNLDoc):\n    __template__ = """# \u2e22rev\u2022title\u2e23"""\n    title: str = Field(description="Title.")\n',
        encoding="utf-8",
    )
    assert cli_main(["stores", "init", "--path", str(owner)]) == 0
    assert cli_main(["models", "add", "broken_link_owner_models:OwnerDoc", "--store", str(owner / ".sldb"), "--pythonpath", str(owner)]) == 0
    capsys.readouterr()
    assert cli_main(["stores", "add", str(owner / ".sldb"), "--name", "owner", "--store", str(store)]) == 0
    capsys.readouterr()
    assert [(s["name"], s["status"]) for s in store_links(store)] == [("owner", "ok")]
    assert "OwnerDoc" in {m.name for m in load_store_index(store).models}  # linking applies what the absent link skipped, no `stores build` needed


def _wipe_index(store):
    from sldb.ports.sqlite import forget
    from sldb.store.io import index_db

    forget(index_db.db_path_of(store))
    for derived in (store / "core", store.parent / ".sldb_cache"):
        shutil.rmtree(derived, ignore_errors=True)
    invalidate_index_cache()


def test_a_declared_model_that_no_longer_imports_opens_the_store_and_is_reported(tmp_path, capsys, caplog):
    """A declared local model whose class was retired (its `model_ref` no longer imports)
    is skipped with a `build/model-missing` warning when the index is rebuilt, the store
    opens with the rest, and `models remove` can then drop it from the declaration."""
    import logging

    from sldb.api import remove_model

    store, root = _declared(tmp_path, capsys)
    declaration = load_declaration(store)
    declaration.models.append({"name": "GhostDoc", "model_ref": "tmpdocs.models:GhostDoc", "path": "tmpdocs/models.py"})
    save_declaration(store, declaration)
    _wipe_index(store)
    capsys.readouterr()
    with caplog.at_level(logging.WARNING):
        assert cli_main(["stores", "check", "--store", str(store)]) == 0
    assert "build/model-missing" in caplog.text and "GhostDoc" in caplog.text
    assert {m.name for m in load_store_index(store).models} == {"TaskDoc"}
    caplog.clear()

    report = build_store(store, root)
    assert report["models_missing"] == [{"name": "GhostDoc", "model_ref": "tmpdocs.models:GhostDoc"}]
    assert cli_main(["stores", "build", "--store", str(store)]) == 0
    assert "alert: [build/model-missing] GhostDoc:" in capsys.readouterr().out

    removed = remove_model(store, "GhostDoc")
    assert removed.name == "GhostDoc" and removed.model_ref == "tmpdocs.models:GhostDoc"
    assert [m["name"] for m in load_declaration(store).models] == ["TaskDoc"]


def test_a_rebuild_applying_a_local_model_does_not_reopen_the_store_being_built(tmp_path, capsys, monkeypatch):
    """While the index is rebuilt, `add_model` (and every other nested open) must use the
    store being built, not resolve/open it again: `open_store`'s `store_exists` probe
    reopens the index the rebuild is writing ('database is locked' in the real case)."""
    from sldb.stores.index_build import build_index

    store, root = _declared(tmp_path, capsys)
    _wipe_index(store)

    def _boom(_path, _extra=None):
        raise AssertionError("store_exists probed the index while it was being built")

    with monkeypatch.context() as mp:
        mp.setattr("sldb.stores.open_store.store_exists", lambda _p: _boom(_p))
        mp.setattr("sldb.stores.store_discovery.store_exists", lambda _p: _boom(_p))
        build_index(store, root)
    assert {m.name for m in load_store_index(store).models} == {"TaskDoc"}
    assert tracked_rows(store, root) == [("TaskDoc", "task.md", "task")]


def test_a_declared_store_that_was_not_built_is_built_on_its_next_open(tmp_path, capsys):
    """`stores check` passed on it with 0 documents in 0 models (inbox 20261020-024137). Since
    the SQLite index (2026-12-07) a store with no index is built from its declaration when it is
    opened, so the check sees the declared documents, not an empty store."""
    store, root = _declared(tmp_path, capsys)
    before = tracked_rows(store, root)
    from sldb.ports.sqlite import forget
    from sldb.store.io import index_db

    forget(index_db.db_path_of(store))
    for derived in (store / "core", store.parent / ".sldb_cache"):
        shutil.rmtree(derived, ignore_errors=True)
    invalidate_index_cache()
    capsys.readouterr()
    assert cli_main(["stores", "check", "--store", str(store)]) == 0
    assert tracked_rows(store, root) == before


def test_a_declared_store_left_empty_by_a_failed_build_fails_the_check(tmp_path, capsys):
    """Governance's case: the build stopped on a broken link after writing an empty index."""
    from sldb.stores.store_skeleton import write_empty_store

    store, root = _declared(tmp_path, capsys)
    for derived in (store / "core", store.parent / ".sldb_cache"):
        shutil.rmtree(derived, ignore_errors=True)
    write_empty_store(store)
    invalidate_index_cache()
    capsys.readouterr()
    assert cli_main(["stores", "check", "--store", str(store)]) == 1
    assert "error: [store/unbuilt]" in capsys.readouterr().out


def test_declare_write_keeps_an_authored_glob_and_adds_only_what_is_missing(tmp_path, capsys):
    """`declare --write` turned `glob: notes/*.md` into the list of its matches (93 lines in
    deskops). The glob is the owner's intent: it stays, and a new link is added beside it."""
    store, root = _declared(tmp_path, capsys)
    (root / "notes").mkdir()
    for stem in ("a", "b"):
        (root / "notes" / f"{stem}.md").write_text(f"# {stem}\n\n## Overview\n\nBody\n", encoding="utf-8")
        assert cli_main(["docs", "track", str(root / "notes" / f"{stem}.md"), "--model", "TaskDoc", "--store", str(store), "--pythonpath", str(root)]) == 0
    authored = load_declaration(store)
    authored.include = [{"model": "TaskDoc", "glob": "notes/*.md"}, {"model": "TaskDoc", "paths": ["task.md"]}]
    save_declaration(store, authored)
    owner = tmp_path / "owner"
    owner.mkdir()
    assert cli_main(["stores", "init", "--path", str(owner)]) == 0
    assert cli_main(["stores", "add", os.path.relpath(owner / ".sldb"), "--name", "owner", "--store", str(store)]) == 0
    (root / "late.md").write_text("# Late\n\n## Overview\n\nBody\n", encoding="utf-8")
    assert cli_main(["docs", "track", str(root / "late.md"), "--model", "TaskDoc", "--store", str(store), "--pythonpath", str(root)]) == 0
    assert cli_main(["stores", "declare", "--store", str(store), "--write"]) == 0
    written = load_declaration(store)
    assert written.include[0] == {"model": "TaskDoc", "glob": "notes/*.md"}
    assert written.include == [{"model": "TaskDoc", "glob": "notes/*.md"}, {"model": "TaskDoc", "paths": ["task.md", "late.md"]}]
    assert [link["name"] for link in written.links] == ["owner"]
    assert undeclared(store, root, written) == []


def test_declare_write_is_stable_on_a_declaration_it_already_completed(tmp_path, capsys):
    store, root = _declared(tmp_path, capsys)
    before = (store / "store.yaml").read_text(encoding="utf-8")
    assert cli_main(["stores", "declare", "--store", str(store), "--write"]) == 0
    assert (store / "store.yaml").read_text(encoding="utf-8") == before


def _model_package(project, package, name="NoteDoc"):
    (project / package).mkdir()
    (project / package / "__init__.py").write_text("", encoding="utf-8")
    (project / package / "models.py").write_text(
        "from pydantic import Field\n"
        "from sldb.models.structured_doc import StructuredNLDoc\n\n"
        f"class {name}(StructuredNLDoc):\n"
        "    __template__ = '# ⸢rev•title⸥'\n"
        "    title: str = Field(description='Title')\n",
        encoding="utf-8",
    )
    return f"{package}.models:{name}"


def test_registering_a_model_declares_it_so_a_clean_clone_rebuilds(tmp_path, capsys):
    """`deskops desk update --apply` registered the new task types in the index but not in
    store.yaml: the CI rebuild said `Model 'TaskCodeDoc' not registered.` (sldb 8b60e889)."""
    project = tmp_path / "project"
    project.mkdir()
    store, root = _declared(project, capsys)
    ref = _model_package(root, "tmpnotes")
    try:
        assert cli_main(["models", "add", ref, "--store", str(store), "--pythonpath", str(root)]) == 0
        (root / "note.md").write_text("# A note\n", encoding="utf-8")
        assert cli_main(["docs", "track", str(root / "note.md"), "--model", "NoteDoc", "--store", str(store), "--pythonpath", str(root)]) == 0
        declared = {m["name"]: m for m in load_declaration(store).models}
        assert declared["NoteDoc"] == {"name": "NoteDoc", "model_ref": ref, "path": "tmpnotes/models.py"}
        (root / ".gitignore").write_text(".sldb_cache/\n", encoding="utf-8")
        subprocess.run(["git", "init", "-q"], cwd=root, check=True)
        assert check_build(store, root, tmp_path / "scratch")["ok"] is True
    finally:
        for name in [m for m in sys.modules if m.startswith("tmpnotes")]:
            del sys.modules[name]


def test_inheriting_a_model_declares_it_with_its_origin(tmp_path, capsys):
    (tmp_path / "project").mkdir()
    store, root = _declared(tmp_path / "project", capsys)
    owner = tmp_path / "owner"
    owner.mkdir()
    ref = _model_package(owner, "ownernotes")
    try:
        assert cli_main(["stores", "init", "--path", str(owner)]) == 0
        assert cli_main(["models", "add", ref, "--store", str(owner / ".sldb"), "--pythonpath", str(owner)]) == 0
        assert cli_main(["stores", "add", os.path.relpath(owner / ".sldb"), "--name", "owner", "--store", str(store)]) == 0
        assert cli_main(["models", "inherit", "owner:NoteDoc", "--store", str(store), "--pythonpath", str(root)]) == 0
        declared = {m["name"]: m for m in load_declaration(store).models}
        assert declared["NoteDoc"] == {"name": "NoteDoc", "model_ref": ref, "origin": "owner"}
        before = (store / "store.yaml").read_text(encoding="utf-8")
        assert cli_main(["models", "inherit", "owner:NoteDoc", "--store", str(store), "--pythonpath", str(root)]) == 0
        assert (store / "store.yaml").read_text(encoding="utf-8") == before
    finally:
        for name in [m for m in sys.modules if m.startswith("ownernotes")]:
            del sys.modules[name]


def test_declare_keeps_a_glob_whose_generated_files_are_not_on_disk_yet(tmp_path, capsys):
    """In a clean clone the generator has not run: `declare --write` listed the 2561 symbol
    docs `knowledge/symbols/*.md` already covers. A glob covers by its pattern."""
    store, root = _declared(tmp_path, capsys)
    (root / "gen").mkdir()
    for stem in ("a", "b"):
        (root / "gen" / f"{stem}.md").write_text(f"# {stem}\n\n## Overview\n\nBody\n", encoding="utf-8")
        assert cli_main(["docs", "track", str(root / "gen" / f"{stem}.md"), "--model", "TaskDoc", "--store", str(store), "--pythonpath", str(root)]) == 0
    authored = load_declaration(store)
    authored.include = [{"model": "TaskDoc", "glob": "gen/*.md"}, {"model": "TaskDoc", "paths": ["task.md"]}]
    save_declaration(store, authored)
    shutil.rmtree(root / "gen")
    assert cli_main(["stores", "declare", "--store", str(store), "--write"]) == 0
    assert load_declaration(store).include == [{"model": "TaskDoc", "glob": "gen/*.md"}, {"model": "TaskDoc", "paths": ["task.md"]}]


# --- `stores build --check --keep DIR`: one build that verifies and leaves the rebuilt copy ---

FACTORY = (
    "import argparse\nDEFAULT = 3\n"
    "def build():\n"
    "    parser = argparse.ArgumentParser(prog='widget')\n"
    "    sub = parser.add_subparsers(dest='command')\n"
    "    run = sub.add_parser('run', help='Run a widget.')\n"
    "    run.add_argument('--limit', type=int, default=DEFAULT)\n"
    "    return parser\n"
)
SELFDOC = ["--factory", "selfdoc_test_factory:build", "--system", "widget"]


def _git(root, *args):
    subprocess.run(["git", "-c", "user.email=t@t", "-c", "user.name=t", *args], cwd=root, check=True, capture_output=True)


def _widget_project(tmp_path, monkeypatch, capsys, name):
    """A small project whose declared store tracks selfdoc reference documents, committed in git."""
    root = tmp_path / name
    root.mkdir()
    monkeypatch.chdir(root)
    (root / "selfdoc_test_factory.py").write_text(FACTORY, encoding="utf-8")
    (root / ".gitignore").write_text(".sldb_cache/\n__pycache__/\n", encoding="utf-8")
    sys.modules.pop("selfdoc_test_factory", None)
    assert cli_main(["stores", "init"]) == 0
    assert cli_main(["selfdoc", "sync", *SELFDOC]) == 0
    assert cli_main(["stores", "declare", "--write"]) == 0
    _git(root, "init", "-q")
    _git(root, "add", "-A")
    _git(root, "commit", "-qm", "project")
    capsys.readouterr()
    return root


def _selfdoc_check(root, monkeypatch, capsys):
    monkeypatch.chdir(root)
    sys.modules.pop("selfdoc_test_factory", None)
    code = cli_main(["selfdoc", "check", *SELFDOC])
    out = capsys.readouterr().out
    return code, json.loads(out[: out.rindex("}") + 1]) if "{" in out else None


def _kept_copy(keep, root):
    return keep.joinpath(*root.resolve().parts[1:])


def test_keep_leaves_the_rebuilt_copy_with_a_usable_store_after_a_passing_check(tmp_path, monkeypatch, capsys):
    root = _widget_project(tmp_path, monkeypatch, capsys, "p")
    keep = tmp_path / "kept"
    assert cli_main(["stores", "build", "--check", "--keep", str(keep)]) == 0
    capsys.readouterr()
    copy = _kept_copy(keep, root)
    assert (copy / ".sldb" / "store.yaml").is_file()
    assert cli_main(["stores", "check", "--store", str(copy / ".sldb")]) == 0


def test_keep_leaves_the_copy_when_the_check_fails(tmp_path, monkeypatch, capsys):
    root = _widget_project(tmp_path, monkeypatch, capsys, "p")
    declaration = load_declaration(root / ".sldb")
    declaration.include = []  # the tracked documents are now undeclared: the check fails
    save_declaration(root / ".sldb", declaration)
    _git(root, "add", "-A")
    _git(root, "commit", "-qm", "undeclare")
    keep = tmp_path / "kept"
    assert cli_main(["stores", "build", "--check", "--keep", str(keep)]) == 1
    capsys.readouterr()
    assert (_kept_copy(keep, root) / ".sldb" / "store.yaml").is_file()


def test_keep_without_check_is_a_usage_error(tmp_path, monkeypatch, capsys):
    root = _widget_project(tmp_path, monkeypatch, capsys, "p")
    keep = tmp_path / "kept"
    assert cli_main(["stores", "build", "--keep", str(keep)]) != 0
    assert not keep.exists()
    assert "--keep only works with --check" in capsys.readouterr().err


def test_keep_refuses_a_directory_that_is_not_empty(tmp_path, monkeypatch, capsys):
    _widget_project(tmp_path, monkeypatch, capsys, "p")
    keep = tmp_path / "kept"
    keep.mkdir()
    (keep / "stale.txt").write_text("x", encoding="utf-8")
    assert cli_main(["stores", "build", "--check", "--keep", str(keep)]) != 0
    assert "not empty" in capsys.readouterr().err
    assert [p.name for p in keep.iterdir()] == ["stale.txt"]


def test_keep_accepts_an_existing_empty_directory(tmp_path, monkeypatch, capsys):
    root = _widget_project(tmp_path, monkeypatch, capsys, "p")
    keep = tmp_path / "kept"
    keep.mkdir()
    assert cli_main(["stores", "build", "--check", "--keep", str(keep)]) == 0
    assert (_kept_copy(keep, root) / ".sldb" / "store.yaml").is_file()


def test_keep_does_not_change_what_the_check_reports(tmp_path, monkeypatch, capsys):
    root = _widget_project(tmp_path, monkeypatch, capsys, "p")
    assert cli_main(["stores", "build", "--check", "--format", "json"]) == 0
    plain = json.loads(capsys.readouterr().out)
    assert cli_main(["stores", "build", "--check", "--format", "json", "--keep", str(tmp_path / "kept")]) == 0
    kept = json.loads(capsys.readouterr().out)
    assert kept.pop("kept") == str(_kept_copy(tmp_path / "kept", root))
    assert kept == plain


def _stale_reference(root):
    """The CLI reference document of `widget run` records a default the parser no longer has."""
    path = root / "knowledge" / "commands" / "cmd-widget-run.md"
    path.write_text(path.read_text(encoding="utf-8").replace('"default": "3"', '"default": "9"'), encoding="utf-8")
    _git(root, "add", "-A")
    _git(root, "commit", "-qm", "stale reference")


@pytest.mark.parametrize("stale", [False, True], ids=["clean", "stale-reference"])
def test_selfdoc_check_on_the_kept_copy_equals_the_one_after_an_in_place_build(tmp_path, monkeypatch, capsys, stale):
    """The job's second step moves from `stores build && selfdoc check` (a second build) to
    `selfdoc check` run inside the copy `--keep` left: same exit and same findings."""
    in_place = _widget_project(tmp_path, monkeypatch, capsys, "a")
    kept_from = _widget_project(tmp_path, monkeypatch, capsys, "b")
    if stale:
        _stale_reference(in_place)
        _stale_reference(kept_from)
    monkeypatch.chdir(in_place)
    assert cli_main(["stores", "build"]) == 0
    capsys.readouterr()
    expected = _selfdoc_check(in_place, monkeypatch, capsys)

    monkeypatch.chdir(kept_from)
    keep = tmp_path / "kept"
    cli_main(["stores", "build", "--check", "--keep", str(keep)])
    capsys.readouterr()
    got = _selfdoc_check(_kept_copy(keep, kept_from), monkeypatch, capsys)

    assert got == expected
    assert (got[1]["changed"] != []) is stale


def test_import_root_de_un_modulo_suelto_en_una_subcarpeta(tmp_path):
    """`modelos:Termino` con el archivo en `wiki-spec/_construccion/modelos.py` importa desde
    esa carpeta, no desde la raíz: sin eso `stores build` salta el modelo del proyecto."""
    from sldb.store.model_import_root import import_root

    assert import_root(tmp_path, "t259modelos:CosaDoc", "wiki-spec/_construccion/t259modelos.py") == tmp_path / "wiki-spec" / "_construccion"
    assert import_root(tmp_path, "pkg.modelos:CosaDoc", "src/pkg/modelos.py") == tmp_path / "src"
    assert import_root(tmp_path, "pkg.modelos:CosaDoc", "pkg/modelos.py") == tmp_path


def test_build_carga_un_modelo_propio_pasado_por_pythonpath(tmp_path, capsys):
    """Un modelo del proyecto en una subcarpeta (cargado con `--pythonpath`) no se pierde al
    reconstruir el índice: `stores build` trackea todos sus documentos y `models show` lo encuentra."""
    root = tmp_path / "project"
    construccion = root / "wiki-spec" / "_construccion"
    construccion.mkdir(parents=True)
    (construccion / "t259modelos.py").write_text(
        "from pydantic import Field\n"
        "from sldb.models.structured_doc import StructuredNLDoc\n\n"
        "class CosaDoc(StructuredNLDoc):\n"
        "    __template__ = '# ⸢rev•title⸥\\n\\n## Overview\\n\\n⸢rev•body⸥'\n"
        "    title: str = Field(description='Title')\n"
        "    body: str = Field(description='Body')\n",
        encoding="utf-8",
    )
    (root / "docs").mkdir()
    for stem in ("uno", "dos"):
        (root / "docs" / f"{stem}.md").write_text("# Cosa\n\n## Overview\n\nBody\n", encoding="utf-8")
    try:
        assert cli_main(["stores", "init", "--path", str(root)]) == 0
        store = root / ".sldb"
        assert cli_main(["models", "add", "t259modelos:CosaDoc", "--store", str(store), "--pythonpath", str(construccion)]) == 0
        for stem in ("uno", "dos"):
            assert cli_main(["docs", "track", str(root / "docs" / f"{stem}.md"), "--model", "CosaDoc", "--store", str(store), "--pythonpath", str(construccion)]) == 0
        capsys.readouterr()
        for derived in (store / "core", root / ".sldb_cache"):
            shutil.rmtree(derived, ignore_errors=True)
        invalidate_index_cache()
        sys.modules.pop("t259modelos", None)
        assert cli_main(["stores", "build", "--store", str(store), "--pythonpath", str(construccion), "--format", "json"]) == 0
        report = json.loads(capsys.readouterr().out)
        assert report["models"] == ["CosaDoc"] and report["models_missing"] == []
        assert sorted(report["tracked"]) == ["docs/dos.md", "docs/uno.md"]
        assert sorted(tracked_rows(store, root)) == [("CosaDoc", "docs/dos.md", "dos"), ("CosaDoc", "docs/uno.md", "uno")]
        assert cli_main(["models", "show", "CosaDoc", "--store", str(store), "--pythonpath", str(construccion)]) == 0
        assert "CosaDoc" in capsys.readouterr().out
        for derived in (store / "core", root / ".sldb_cache"):
            shutil.rmtree(derived, ignore_errors=True)
        invalidate_index_cache()
        sys.modules.pop("t259modelos", None)
        api_report = api_build_store(store, pythonpath=str(construccion))
        assert api_report["models"] == ["CosaDoc"] and api_report["models_missing"] == []
        assert sorted(api_report["tracked"]) == ["docs/dos.md", "docs/uno.md"]
    finally:
        sys.modules.pop("t259modelos", None)


def test_a_build_repoints_a_model_whose_declared_model_ref_changed_and_keeps_its_documents(tmp_path, capsys):
    """The declaration moves a registered model to another class of the same name (a package
    turned it into data): `stores build` registers the new reference, with its documents."""
    from sldb.api import doc_exists, load_registered_model

    store, root = _declared(tmp_path, capsys)
    moved = root / "tmpdocs" / "moved.py"
    moved.write_text((root / "tmpdocs" / "models.py").read_text(encoding="utf-8"), encoding="utf-8")
    declaration = load_declaration(store)
    declaration.models[0] = {**declaration.models[0], "model_ref": "tmpdocs.moved:TaskDoc", "path": "tmpdocs/moved.py"}
    save_declaration(store, declaration)
    report = build_store(store, root)
    assert report["models"] == ["TaskDoc"]
    entry = next(m for m in load_store_index(store).models if m.name == "TaskDoc")
    assert (entry.model_ref, entry.path) == ("tmpdocs.moved:TaskDoc", "tmpdocs/moved.py")
    assert load_registered_model(store, "TaskDoc", str(root)).model_type.__module__ == "tmpdocs.moved"
    assert doc_exists(store, "task") and build_store(store, root)["models"] == []
    assert cli_main(["stores", "check", "--store", str(store), "--quiet"]) == 0


def test_an_inherited_model_that_no_longer_imports_is_skipped_and_the_rest_build(tmp_path, capsys, caplog):
    """A linked store's model whose class no longer imports (an archived store's package) is
    skipped with `build/model-missing`; the build applies the rest instead of dying."""
    import logging

    from sldb.stores.apply_declared_models import apply_models

    here = tmp_path / "here"
    here.mkdir()
    store, root = _declared(here, capsys)
    archived = tmp_path / "archived"
    (archived / "archived_pkg").mkdir(parents=True)
    (archived / "archived_pkg" / "__init__.py").write_text("", encoding="utf-8")
    (archived / "archived_pkg" / "models.py").write_text(
        "from pydantic import Field\nfrom sldb.models.structured_doc import StructuredNLDoc\n\n\n"
        "class MoveDoc(StructuredNLDoc):\n    __template__ = '# \u2e22rev\u2022title\u2e23'\n    title: str = Field(description='Title.')\n",
        encoding="utf-8")
    assert cli_main(["stores", "init", "--path", str(archived)]) == 0
    assert cli_main(["models", "add", "archived_pkg.models:MoveDoc", "--store", str(archived / ".sldb"), "--pythonpath", str(archived)]) == 0
    (archived / "archived_pkg" / "__init__.py").write_text("raise ImportError('archived')\n", encoding="utf-8")
    for name in [n for n in sys.modules if n.startswith("archived_pkg")]:
        del sys.modules[name]
    assert cli_main(["stores", "add", str(archived / ".sldb"), "--name", "archived", "--store", str(store)]) == 0
    declaration = load_declaration(store)
    declaration.models.append({"name": "MoveDoc", "model_ref": "archived_pkg.models:MoveDoc", "origin": "archived"})
    with caplog.at_level(logging.WARNING):
        assert apply_models(store, root, declaration) == []
    assert "skipping inherited model 'MoveDoc' from 'archived'" in caplog.text
