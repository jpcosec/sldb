"""`sldb.api` store operations: open, read, link, refresh indexes; and the `sldb.cli` bridges over them."""

from __future__ import annotations

import os
from pathlib import Path

import pytest

from sldb.api import extract_payload, link_store, open_store, read_store, store_exists, track_document_file, unprepare_store, update_store_indexes
from sldb.api.stores.indexed_documents import indexed_documents
from sldb.runtime.validation import extract_model_data
from sldb.store.io import load_documents_index, load_models_index, load_semantic_index
from sldb.store.io.utils import yaml_dump
from sldb.store.layout import legacy_semantic_index_path, legacy_store_index_path
from sldb.cli import main as cli_main
from sldb.api.stores.store_context import get_store_context
from sldb.core.exceptions import SLDBStoreError, SLDBStoreNotFoundError, SLDBStoreNotPreparedError
from sldb.store.io import index_db, load_store_index

import importlib.util as _ilu
from pathlib import Path as _P

_spec = _ilu.spec_from_file_location("_api_test_conftest", _P(__file__).with_name("conftest.py"))
_conftest = _ilu.module_from_spec(_spec)
_spec.loader.exec_module(_conftest)
MODULE, PAYLOAD = _conftest.MODULE, _conftest.PAYLOAD
from test_documents_shards import _store


def test_open_store_resolves_store_and_project_root(api_store):
    location = open_store(str(api_store.store))
    assert location.store_path == api_store.store.resolve()
    assert location.project_root == api_store.root.resolve()
    assert get_store_context(str(api_store.store)) == (location.store_path, location.project_root)


def test_open_store_without_store_outside_any_project_raises(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    with pytest.raises(SLDBStoreNotFoundError, match="init --path"):
        open_store(None)


def test_link_store_records_link_and_refuses_duplicates(api_store, tmp_path):
    other = tmp_path / "other"
    other.mkdir()
    assert cli_main(["stores", "init", "--path", str(other)]) == 0
    linked = link_store(api_store.store, other / ".sldb", "shared")
    assert (linked.name, linked.path) == ("shared", "../other/.sldb")
    assert [s.name for s in load_store_index(api_store.store).stores] == ["shared"]
    with pytest.raises(SLDBStoreError, match="already linked"):
        link_store(api_store.store, other / ".sldb", "shared")


def test_link_store_refuses_a_directory_without_store(api_store, tmp_path):
    with pytest.raises(SLDBStoreNotFoundError, match="No store at"):
        link_store(api_store.store, tmp_path / "nowhere" / ".sldb", "ghost")


def test_update_store_indexes_reports_a_complete_refresh(api_store):
    report = update_store_indexes(api_store.store, api_store.pythonpath)
    assert report.complete
    assert report.store_path == api_store.store.resolve()
    assert report.semantic_index.docs_processed >= 0


def test_update_store_indexes_skips_a_missing_document(api_store):
    (api_store.root / "login.md").unlink()
    report = update_store_indexes(api_store.store, api_store.pythonpath)
    assert report.skipped_documents == ["login"]
    assert not report.complete
    assert cli_main(["stores", "update", "--store", str(api_store.store), "--pythonpath", api_store.pythonpath]) == 1


def test_scaffold_store_and_build_store_are_public_and_bridged_by_the_cli(api_store, capsys):
    """GD26: the scaffold of folders and seeds is an `sldb.api` function and a `stores` subcommand."""
    from sldb.api import ScaffoldReport, Seed, StoreDeclaration, build_store, scaffold_store
    from sldb.api.stores.declare_store import declare_store
    from sldb.api.stores.store_declaration import save_declaration

    save_declaration(api_store.store, declare_store(api_store.store, api_store.root))
    declaration = StoreDeclaration(folders=["inbox"], seeds=[Seed(path="inbox/.keep", text="")])
    report = scaffold_store(api_store.store, declaration=declaration, apply=True)
    assert isinstance(report, ScaffoldReport) and report.created == ["inbox", "inbox/.keep"]
    assert build_store(api_store.store)["scaffold"] == {"created": [], "rewritten": [], "present": [], "conflicts": []}
    assert cli_main(["stores", "scaffold", "--store", str(api_store.store), "--format", "json"]) == 0
    assert "created" in capsys.readouterr().out


def _snapshot(root: Path) -> set[tuple[str, int, int]]:
    """(path, mtime_ns, size) of every file under `root`."""
    return {(str(p), p.stat().st_mtime_ns, p.stat().st_size) for p in root.rglob("*") if p.is_file()}


def _legacy_store(tmp_path: Path) -> Path:
    """A root-level legacy store, built as `tests/store/test_legacy_layout_migration.py` does."""
    (tmp_path / "built").mkdir()
    built, built_root = _store(tmp_path / "built", 3)
    store = tmp_path / "legacy" / ".sldb"
    (store / "models").mkdir(parents=True)
    (store / "documents").mkdir()
    index = load_store_index(built)
    for model in index.models:
        model_index = load_models_index(built_root / model.models_index)
        documents = load_documents_index(built_root / model_index.documents_index)
        (store / "documents" / f"{model.name}.yaml").write_text(
            yaml_dump({"documents": [doc.model_dump() for doc in documents.documents]}), encoding="utf-8"
        )
        data = model_index.model_dump()
        data["documents_index"] = f".sldb/documents/{model.name}.yaml"
        data.pop("sections_index", None)
        (store / "models" / f"{model.name}.yaml").write_text(yaml_dump(data), encoding="utf-8")
        model.models_index = f".sldb/models/{model.name}.yaml"
    legacy_semantic_index_path(store).write_text(yaml_dump(load_semantic_index(built).model_dump()), encoding="utf-8")
    legacy_store_index_path(store).write_text(yaml_dump(index.model_dump()), encoding="utf-8")
    return store


def _assert_not_prepared(store):
    """La lectura pública de un store sin preparar lanza 'store not prepared'."""
    with pytest.raises(SLDBStoreError, match="store not prepared"):
        read_store(store)


def test_read_store_writes_nothing_on_a_prepared_store(api_store):
    open_store(api_store.store)
    before = _snapshot(api_store.root)
    location = read_store(api_store.store)
    assert (location.store_path, location.project_root) == (api_store.store.resolve(), api_store.root.resolve())
    assert _snapshot(api_store.root) == before


def test_anchors_check_with_only_the_mtime_moved_writes_nothing_in_the_store(api_store):
    """A fresh clone moves every mtime and keeps every hash: reading (`anchors check`,
    `read_store`) leaves `.sldb/` byte for byte as it was (the WAL sidecars SQLite
    manages are not the store's bytes), keeps the verified stat in `.sldb_cache/`, and a
    document whose content actually moved is still detected as stale."""
    from sldb.api.stores.stale_scan import stale_documents
    from sldb.store.io import index_documents

    def snapshot() -> dict[str, bytes]:
        return {str(p.relative_to(api_store.store)): p.read_bytes() for p in sorted(api_store.store.rglob("*"))
                if p.is_file() and not p.name.endswith(("-wal", "-shm"))}

    doc = api_store.root / "login.md"
    st = doc.stat()
    os.utime(doc, ns=(st.st_atime_ns, st.st_mtime_ns + 5_000_000_000))
    before, states_before = snapshot(), index_documents.document_states(api_store.store)
    assert cli_main(["anchors", "check", "--store", str(api_store.store)]) == 0
    assert snapshot() == before
    assert index_documents.document_states(api_store.store) == states_before
    assert (api_store.root / ".sldb_cache" / "file_states.json").is_file()
    read_store(api_store.store)
    assert snapshot() == before
    assert index_documents.document_states(api_store.store) == states_before
    api_store.write_document("login", {**PAYLOAD, "tags": ["autx"]})
    assert stale_documents(api_store.store, api_store.root) == {"TicketDoc": ["login"]}


def test_read_store_refuses_an_unprepared_store_and_leaves_it_unmigrated(tmp_path):
    store = _legacy_store(tmp_path)
    before = _snapshot(store.parent)
    _assert_not_prepared(store)
    with pytest.raises(SLDBStoreNotPreparedError, match="store not prepared: run `sldb stores update`"):
        read_store(store)
    assert _snapshot(store.parent) == before
    assert legacy_store_index_path(store).exists() and not index_db.has_store(store)  # nothing migrated into the index


def test_unprepare_store_leaves_the_store_existing_but_not_prepared(api_store):
    from sldb.api import unprepare_store

    open_store(api_store.store)
    read_store(api_store.store)  # prepared: the public read does not raise
    unprepare_store(api_store.store)
    assert not index_db.db_path_of(api_store.store).is_file()
    _assert_not_prepared(api_store.store)
    assert store_exists(api_store.store)
    unprepare_store(api_store.store)  # idempotent: already unprepared
    _assert_not_prepared(api_store.store)
    assert store_exists(api_store.store)


def test_mark_document_stale_leaves_the_document_stale_without_a_node(api_store):
    from sldb.api import load_edge_index, mark_document_stale

    before = load_edge_index(api_store.store, include_linked=False)
    assert before.node("TicketDoc:login") is not None and "TicketDoc:login" not in before.stale
    mark_document_stale(api_store.store, "TicketDoc", "login")
    index = load_edge_index(api_store.store, include_linked=False)
    assert "TicketDoc:login" in index.stale
    assert index.node("TicketDoc:login") is None


def test_store_changes_reports_a_hand_edits_data_mutation_without_absorbing_it(api_store):
    """Read-only: the mutation is reported as it stands, the index hash does not move, and
    opening the store afterwards (which absorbs the edit) does not rewrite what was reported."""
    from sldb.api import open_store, store_changes, store_fingerprint

    path = api_store.root / "login.md"
    path.write_text(path.read_text(encoding="utf-8").replace("Broken login", "Still broken"), encoding="utf-8")
    before = store_fingerprint(api_store.store).store_hash
    changes = store_changes(api_store.store, pythonpath=api_store.pythonpath)
    assert changes["data_mutation"] == [{"model": "TicketDoc", "name": "login", "export_id": "TicketDoc:login", "path": "login.md", "changed_fields": ["title"]}]
    assert "TicketDoc:login" in changes["stale"]
    assert store_fingerprint(api_store.store).store_hash == before, "the read must not re-index the edit"
    open_store(api_store.store)  # absorbs the hand edit, as every open does
    assert changes["data_mutation"][0]["export_id"] == "TicketDoc:login", "what was reported stands"
    assert store_changes(api_store.store, pythonpath=api_store.pythonpath)["data_mutation"] == []


def test_store_exists_is_true_for_a_declared_store_without_its_index_and_false_for_a_plain_folder(tmp_path):
    store = tmp_path / ".sldb"
    store.mkdir()
    (store / "store.yaml").write_text("stores: []\n", encoding="utf-8")
    plain = tmp_path / "plain"
    plain.mkdir()
    assert store_exists(store)
    assert store_exists(str(store))
    _assert_not_prepared(store)  # declared, but its index is not built yet
    assert not store_exists(plain)
    assert not store_exists(tmp_path / "missing" / ".sldb")


def test_read_store_says_not_found_when_the_store_directory_does_not_exist(tmp_path):
    store = tmp_path / ".sldb"
    with pytest.raises(SLDBStoreNotFoundError, match=r"^store not found: ") as error:
        read_store(store)
    assert isinstance(error.value, SLDBStoreError) and not isinstance(error.value, SLDBStoreNotPreparedError)
    assert str(store.resolve()) in str(error.value) and "not prepared" not in str(error.value)
    assert not store.exists()
    with pytest.raises(SLDBStoreNotFoundError, match=r"^store not found: "):
        unprepare_store(store)


def test_read_store_says_not_prepared_when_the_store_exists_without_its_index(tmp_path):
    store = tmp_path / ".sldb"
    store.mkdir()
    with pytest.raises(SLDBStoreNotPreparedError, match=r"^store not prepared: run `sldb stores update` \(") as error:
        read_store(store)
    assert isinstance(error.value, SLDBStoreError) and not isinstance(error.value, SLDBStoreNotFoundError)


def test_store_error_subclasses_are_exported_from_sldb_api():
    import sldb.api as api

    assert issubclass(SLDBStoreNotFoundError, SLDBStoreError) and issubclass(SLDBStoreNotPreparedError, SLDBStoreError)
    assert api.SLDBStoreNotFoundError is SLDBStoreNotFoundError and api.SLDBStoreNotPreparedError is SLDBStoreNotPreparedError
    assert {"SLDBStoreNotFoundError", "SLDBStoreNotPreparedError"} <= set(api.__all__)


def test_read_store_sees_a_document_added_by_another_open_store(api_store):
    first = read_store(api_store.store)
    assert [d["name"] for d in indexed_documents(first.store_path)] == ["login"]
    path = api_store.write_document("logout", {**PAYLOAD, "title": "Broken logout"})
    track_document_file(api_store.store, "TicketDoc", path, "logout", api_store.pythonpath)
    second = read_store(api_store.store)
    assert sorted(d["name"] for d in indexed_documents(second.store_path)) == ["login", "logout"]


def test_extract_payload_matches_extract_model_data(api_store):
    from sldb.api import resolve_model_ref

    model_type = resolve_model_ref(f"{MODULE}:TicketDoc", api_store.pythonpath)
    markdown = (api_store.root / "login.md").read_text(encoding="utf-8")
    assert extract_payload(model_type, markdown) == extract_model_data(model_type, markdown)
    assert extract_payload(model_type, markdown)["title"] == PAYLOAD["title"]


def _other_store(tmp_path: Path) -> Path:
    other = tmp_path / "other"
    other.mkdir()
    assert cli_main(["stores", "init", "--path", str(other)]) == 0
    return other / ".sldb"


def _add_link(api_store, text: str, *extra: str) -> str:
    assert cli_main(["stores", "add", text, "--name", "other", "--store", str(api_store.store), *extra]) == 0
    return load_store_index(api_store.store).stores[0].path


def _linked(api_store) -> list[Path]:
    from sldb.store.query import _linked_stores

    return [p for p, _ in _linked_stores(api_store.store)]


def test_stores_add_keeps_an_absolute_path_absolute(api_store, tmp_path):
    other = _other_store(tmp_path)
    assert _add_link(api_store, str(other)) == str(other)
    assert _linked(api_store) == [other.resolve()]


def test_stores_add_keeps_a_home_path_as_written_and_reads_it_with_home(api_store, tmp_path, monkeypatch):
    other = _other_store(tmp_path)
    monkeypatch.setenv("HOME", str(tmp_path))
    assert _add_link(api_store, "~/other/.sldb") == "~/other/.sldb"
    assert _linked(api_store) == [other.resolve()]


def test_stores_add_keeps_a_variable_path_as_written_and_reads_it_with_the_variable(api_store, tmp_path, monkeypatch):
    other = _other_store(tmp_path)
    monkeypatch.setenv("SLDB_TEST_ROOT", str(tmp_path))
    assert _add_link(api_store, "$SLDB_TEST_ROOT/other/.sldb") == "$SLDB_TEST_ROOT/other/.sldb"
    assert _linked(api_store) == [other.resolve()]
    assert _add_link(api_store, "${SLDB_TEST_ROOT}/other/.sldb", "--replace") == "${SLDB_TEST_ROOT}/other/.sldb"
    assert cli_main(["stores", "remove", "other", "--store", str(api_store.store)]) == 0
    assert load_store_index(api_store.store).stores == []


def test_stores_add_keeps_a_relative_path_relative_to_the_root(api_store, tmp_path, monkeypatch):
    other = _other_store(tmp_path)
    monkeypatch.chdir(tmp_path)
    rel = _add_link(api_store, "other/.sldb")
    assert rel == os.path.relpath(other, api_store.root)
    assert _linked(api_store) == [other.resolve()]


def _named_store(tmp_path: Path, name: str) -> Path:
    home = tmp_path / name
    home.mkdir(parents=True)
    assert cli_main(["stores", "init", "--path", str(home)]) == 0
    return home / ".sldb"


def _know(catalog: Path, name: str, store: Path) -> None:
    assert cli_main(["stores", "add", str(store), "--name", name, "--store", str(catalog)]) == 0


def _catalog(tmp_path: Path, monkeypatch, *known: tuple[str, Path]) -> Path:
    """A machine catalog (the global store) that knows the given `(name, .sldb)` stores."""
    catalog = _named_store(tmp_path, "machine")
    monkeypatch.setattr("sldb.store.catalog._catalog_path", lambda: catalog.resolve())
    for name, store in known:
        _know(catalog, name, store)
    return catalog


def _link_from_another_machine(api_store, tmp_path: Path, name: str = "shared") -> Path:
    """A link versioned elsewhere: the store exists here, the recorded path points nowhere."""
    from sldb.store.io import save_store_index

    other = _named_store(tmp_path, "other")
    _know(api_store.store, name, other)
    index = load_store_index(api_store.store)
    index.stores = [s.model_copy(update={"path": "../../somewhere/else/.sldb"}) if s.name == name else s for s in index.stores]
    save_store_index(api_store.store, index)
    return other


def test_a_link_whose_path_is_not_here_resolves_by_the_name_the_machine_knows(api_store, tmp_path, monkeypatch):
    from sldb.api.stores.store_links import find_link
    from sldb.store.query import _linked_stores

    other = _link_from_another_machine(api_store, tmp_path)
    catalog = _catalog(tmp_path, monkeypatch)
    assert find_link(api_store.store.resolve(), "shared")["status"] == "missing"
    assert _linked_stores(api_store.store.resolve()) == []
    _know(catalog, "shared", other)
    link = find_link(api_store.store.resolve(), "shared")
    assert (link["status"], link["by"], link["resolved"], link["path"]) == ("ok", "name", str(other.resolve()), "../../somewhere/else/.sldb")
    assert _linked_stores(api_store.store.resolve()) == [(other.resolve(), "shared")]


def test_the_recorded_path_wins_over_the_catalog_when_a_store_is_there(api_store, tmp_path, monkeypatch):
    from sldb.store.query import _linked_stores

    other = _named_store(tmp_path, "other")
    _know(api_store.store, "shared", other)
    _catalog(tmp_path, monkeypatch, ("shared", _named_store(tmp_path, "twin")))
    assert _linked_stores(api_store.store.resolve()) == [(other.resolve(), "shared")]


def test_two_stores_under_one_name_in_the_catalog_are_not_chosen_between(api_store, tmp_path, monkeypatch):
    from sldb.api.stores.store_links import find_link
    from sldb.store.io import save_store_index
    from sldb.store.models import StoreEntry

    other = _link_from_another_machine(api_store, tmp_path)
    catalog = _catalog(tmp_path, monkeypatch)
    index = load_store_index(catalog)
    index.stores = [StoreEntry(name="shared", path=str(other)), StoreEntry(name="shared", path=str(_named_store(tmp_path, "twin")))]
    save_store_index(catalog, index)
    assert find_link(api_store.store.resolve(), "shared")["status"] == "missing"


def test_a_build_keeps_the_declared_path_when_the_store_is_found_by_name(api_store, tmp_path, monkeypatch):
    from sldb.store.query import _linked_stores

    other = _named_store(tmp_path, "other")
    _know(api_store.store, "shared", other)
    assert cli_main(["stores", "declare", "--write", "--store", str(api_store.store)]) == 0
    declaration = api_store.store / "store.yaml"
    recorded = next(s.path for s in load_store_index(api_store.store).stores)
    declaration.write_text(declaration.read_text(encoding="utf-8").replace(recorded, "../../somewhere/else/.sldb"), encoding="utf-8")
    _catalog(tmp_path, monkeypatch, ("shared", other))
    assert cli_main(["stores", "build", "--store", str(api_store.store)]) == 0
    assert [(s.name, s.path) for s in load_store_index(api_store.store).stores] == [("shared", "../../somewhere/else/.sldb")]
    assert _linked_stores(api_store.store.resolve()) == [(other.resolve(), "shared")]


def test_recording_a_declared_link_again_keeps_its_place_in_store_yaml(api_store, tmp_path):
    """Rebuilding the derived index records each declared link again (`apply_links`); a link
    already declared keeps its position, so a read never reorders a versioned store.yaml."""
    from sldb.api.stores.declaration_links import declare_link
    from sldb.api.stores.store_declaration import load_declaration

    assert cli_main(["stores", "declare", "--write", "--store", str(api_store.store)]) == 0
    declaration = load_declaration(api_store.store)
    declaration.links = [{"name": "first", "path": "../a/.sldb"}, {"name": "second", "path": "../b/.sldb"}]
    from sldb.api.stores.store_declaration import save_declaration

    save_declaration(api_store.store, declaration)
    declare_link(api_store.store, "first", "../a/.sldb")
    assert [link["name"] for link in load_declaration(api_store.store).links] == ["first", "second"]
    declare_link(api_store.store, "second", "../moved/.sldb")
    assert load_declaration(api_store.store).links == [{"name": "first", "path": "../a/.sldb"}, {"name": "second", "path": "../moved/.sldb"}]
    declare_link(api_store.store, "third", "../c/.sldb")
    declare_link(api_store.store, "first", None)
    assert [link["name"] for link in load_declaration(api_store.store).links] == ["second", "third"]


def test_check_store_lists_each_model_with_its_documents_as_the_cli_json(api_store, capsys):
    """`check_store` carries `models` (each document's note), the same as `stores check
    --format json`, so a caller reads it in process instead of running the CLI."""
    import json

    from sldb.api import check_store

    (api_store.root / "login.md").write_text((api_store.root / "login.md").read_text(encoding="utf-8") + "\nEdited.\n", encoding="utf-8")
    capsys.readouterr()
    cli_main(["stores", "check", "--store", str(api_store.store), "--pythonpath", api_store.pythonpath, "--format", "json"])
    printed = json.loads(capsys.readouterr().out)
    report = check_store(api_store.store, api_store.root, api_store.pythonpath)
    assert report["models"] == printed["models"]
    assert [(d["name"], d["note"]) for d in report["models"][0]["documents"]] == [("login", printed["models"][0]["documents"][0]["note"])]
