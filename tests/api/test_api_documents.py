"""`sldb.api` document operations and the `sldb.cli` bridges over them."""

from __future__ import annotations

from types import SimpleNamespace

import sys
import warnings

import pytest
from pydantic import ValidationError

import sldb.api as api
from sldb.api.stores.declare_store import declare_store
from sldb.api.stores.store_declaration import save_declaration
from sldb.cli.commands.fields_save import save_payload
from sldb.core.exceptions import SLDBError, SLDBPayloadSaveError, SLDBStoreError, SLDBValidationError
from sldb.store.query import load_runtime_documents

from sldb.store.runtime_cache import invalidate_runtime_cache
from tests.store.invalid_memo_store import store_with_invalid  # noqa: F401 - the fixture

from .conftest import MODULE, PAYLOAD
from sldb.api.documents.move_document import move_document


def _title(api_store, name: str) -> str:
    docs = load_runtime_documents(api_store.store, api.resolve_model_ref, api_store.pythonpath)
    return next(d.payload["title"] for d in docs if d.name == name)


def test_save_document_payload_rewrites_markdown_and_indexes(api_store):
    saved = api.save_document_payload(api_store.store, "TicketDoc", "login", {**PAYLOAD, "title": "Fixed login"}, api_store.pythonpath)
    assert saved.path.resolve() == (api_store.root / "login.md").resolve()
    assert "# Fixed login" in saved.path.read_text(encoding="utf-8")
    api.open_store(api_store.store)
    assert _title(api_store, "login") == "Fixed login"


def test_save_document_payload_refuses_unknown_documents_and_models(api_store):
    with pytest.raises(SLDBPayloadSaveError, match="Doc 'ghost' not registered."):
        api.save_document_payload(api_store.store, "TicketDoc", "ghost", PAYLOAD, api_store.pythonpath)
    with pytest.raises(SLDBPayloadSaveError, match="Model 'NopeDoc' not registered."):
        api.save_document_payload(api_store.store, "NopeDoc", "login", PAYLOAD, api_store.pythonpath)


def test_docs_update_merge_mixes_a_partial_payload_with_the_current_one(api_store):
    """`docs update --merge` applies the given keys (first level) over the document's current
    payload and saves it with the usual validation; without `--merge` the partial payload fails."""
    from sldb.cli import main as cli_main

    args = ["docs", "update", "login", '{"status": "closed", "tags": ["billing"]}', "--store", str(api_store.store), "--pythonpath", api_store.pythonpath]
    with pytest.raises(SystemExit):
        cli_main(args)
    assert cli_main([*args, "--merge"]) == 0
    docs = load_runtime_documents(api_store.store, api.resolve_model_ref, api_store.pythonpath)
    payload = next(d.payload for d in docs if d.name == "login")
    assert payload["title"] == "Broken login"  # kept from the current payload
    assert payload["status"] == "closed"  # applied from the partial payload
    assert payload["tags"] == ["billing"]  # a given key replaces its value whole


def test_docs_update_on_an_unregistered_page_on_disk_names_docs_track(api_store):
    """A page that exists on disk but was never tracked: `docs update` fails naming
    `docs track` (with the path), not a bare 'Doc not found'."""
    from sldb.cli import main as cli_main

    page = api_store.root / "pagina-suelta.md"
    page.write_text("# Suelta\n\n## Body\n\nSuelta.\n", encoding="utf-8")

    with pytest.raises(SystemExit, match=r"pagina-suelta\.md.*docs track"):
        cli_main(["docs", "update", str(page), '{"status": "closed"}', "--store", str(api_store.store), "--pythonpath", api_store.pythonpath])
    with pytest.raises(SystemExit, match=r"pagina-suelta\.md.*docs track"):
        cli_main(["docs", "update", "pagina-suelta", '{"status": "closed"}', "--store", str(api_store.store), "--pythonpath", api_store.pythonpath])


def test_cli_save_payload_still_exits_with_the_message(api_store):
    doc = SimpleNamespace(model_name="TicketDoc", name="ghost")
    with pytest.raises(SystemExit, match="Doc 'ghost' not registered."):
        save_payload(doc, PAYLOAD, str(api_store.store), api_store.pythonpath)


def test_create_document_leaves_no_file_when_tracking_fails(api_store, monkeypatch):
    import sldb.api.documents.create_document as create_module

    def boom(*args, **kwargs):
        raise SLDBStoreError("track failed")

    monkeypatch.setattr(create_module, "track_document", boom)
    target = api_store.root / "inbox" / "note.md"
    with pytest.raises(SLDBStoreError, match="track failed"):
        api.create_document(api_store.store, "TicketDoc", target, PAYLOAD, "note", api_store.pythonpath)
    assert not target.exists()


def test_create_document_restores_the_overwritten_file_when_tracking_fails(api_store, monkeypatch):
    import sldb.api.documents.create_document as create_module

    monkeypatch.setattr(create_module, "track_document", lambda *a, **k: (_ for _ in ()).throw(SLDBStoreError("track failed")))
    target = api_store.root / "note.md"
    target.write_text("prior content\n", encoding="utf-8")
    with pytest.raises(SLDBStoreError, match="track failed"):
        api.create_document(api_store.store, "TicketDoc", target, PAYLOAD, "note", api_store.pythonpath)
    assert target.read_text(encoding="utf-8") == "prior content\n"


def test_track_document_file_refuses_a_file_the_model_cannot_read(api_store):
    (api_store.root / "broken.md").write_text("not a ticket\n", encoding="utf-8")
    with pytest.raises((SLDBValidationError, ValidationError)):
        api.track_document_file(api_store.store, "TicketDoc", "broken.md", pythonpath=api_store.pythonpath)


def test_track_document_file_resolves_relative_paths_against_the_project_root(api_store):
    api_store.write_document("signup", PAYLOAD)
    tracked = api.track_document_file(api_store.store, "TicketDoc", "signup.md", pythonpath=api_store.pythonpath, force=True)
    assert (tracked.model, tracked.name, tracked.path) == ("TicketDoc", "signup", (api_store.root / "signup.md").resolve())


def test_untrack_document_drops_it_from_the_store(api_store):
    api.track_document_file(api_store.store, "TicketDoc", api_store.write_document("signup", PAYLOAD), pythonpath=api_store.pythonpath)
    untracked = api.untrack_document(api_store.store, "signup", api_store.pythonpath)
    assert (untracked.model, untracked.name) == ("TicketDoc", "signup")
    assert (api_store.root / "signup.md").exists()
    with pytest.raises(SLDBError, match="not found"):
        api.untrack_document(api_store.store, "signup", api_store.pythonpath)


def test_a_document_can_be_named_by_its_absolute_path(api_store):
    """The store records paths relative to the project root; an absolute one used to miss."""
    path = (api_store.root / "signup.md").resolve()
    api.track_document_file(api_store.store, "TicketDoc", api_store.write_document("signup", PAYLOAD), pythonpath=api_store.pythonpath)
    deleted = api.delete_document(api_store.store, str(path), api_store.pythonpath)
    assert (deleted.model, deleted.name) == ("TicketDoc", "signup")
    assert not path.exists()


def test_payload_paths_read_and_write_dotted_paths():
    payload = {"items": [{"name": "a"}]}
    api.deep_set(payload, "items.0.name", "b")
    api.deep_set(payload, "meta.owner", "jp", create=True)
    assert api.deep_get(payload, "items.0.name") == "b"
    assert api.deep_delete(payload, "meta.owner") == {"items": [{"name": "b"}], "meta": {}}
    with pytest.raises(TypeError):
        api.ensure_list(payload, "meta")


def test_move_document_moves_the_file_and_keeps_the_name(api_store):
    moved = move_document(api_store.store, "login", "tickets/login.md", api_store.pythonpath)
    assert (moved.model, moved.name, moved.path) == ("TicketDoc", "login", (api_store.root / "tickets" / "login.md").resolve())
    assert not (api_store.root / "login.md").exists()
    assert api.doc_status(api_store.store, "login").exists
    assert _title(api_store, "login") == "Broken login"


def test_move_document_refuses_a_taken_destination_without_moving(api_store):
    (api_store.root / "taken.md").write_text("# Taken\n", encoding="utf-8")
    with pytest.raises(SLDBStoreError, match="already exists"):
        move_document(api_store.store, "login", "taken.md", api_store.pythonpath)
    assert (api_store.root / "login.md").exists()


def test_load_runtime_documents_skip_returns_the_sound_ones_and_names_the_invalid(store_with_invalid):
    root, sp, py = store_with_invalid
    loaded = api.load_runtime_documents(sp, py, on_invalid="skip")
    assert isinstance(loaded, api.RuntimeDocuments)
    assert [d.name for d in loaded.documents] == ["c"]
    assert [(i.path, i.model) for i in loaded.invalid] == [("a.md", "Memo"), ("b.md", "Memo")]
    assert all(isinstance(i, api.InvalidDocument) and "status bad is not a status" in i.error for i in loaded.invalid)


def test_load_runtime_documents_raise_names_the_path_of_the_invalid_document(store_with_invalid):
    root, sp, py = store_with_invalid
    with pytest.raises(SLDBValidationError, match=r"(?s)^a\.md:.*status bad is not a status") as raised:
        api.load_runtime_documents(sp, py)
    assert isinstance(raised.value.__cause__, ValidationError)


UNRESOLVED_MODULE = "sldb_doc_unresolved_check_models"
_UNRESOLVED_MODELS = '''from pydantic import Field
from sldb import StructuredNLDoc


class NoteDoc(StructuredNLDoc):
    __template__ = """---
status: ⸢rev•status⸥
---

# ⸢rev•title⸥
"""
    title: str = Field(description="Title.")
    status: str = Field(description="Status.")
'''


def _store_with_unresolvable_model(tmp_path):
    """A store whose only model imported when tracked and no longer does: the module file is
    deleted and dropped from `sys.modules`, so no candidate root can import it."""
    module_path = tmp_path / f"{UNRESOLVED_MODULE}.py"
    module_path.write_text(_UNRESOLVED_MODELS, encoding="utf-8")
    sys.modules.pop(UNRESOLVED_MODULE, None)
    invalidate_runtime_cache()
    root = tmp_path / "world"
    root.mkdir()
    sp = api.init_store(root).store_path
    py = str(tmp_path)
    api.add_model(sp, f"{UNRESOLVED_MODULE}:NoteDoc", py)
    api.create_document(sp, "NoteDoc", root / "note.md", {"title": "n", "status": "open"}, "note", py)
    module_path.unlink()
    sys.modules.pop(UNRESOLVED_MODULE, None)
    invalidate_runtime_cache()
    return sp, py, module_path


def test_load_runtime_documents_skip_names_the_unresolved_model(tmp_path):
    sp, py, _ = _store_with_unresolvable_model(tmp_path)
    loaded = api.load_runtime_documents(sp, py, on_invalid="skip")
    assert [d.name for d in loaded.documents] == [] and loaded.invalid == []
    assert len(loaded.unresolved_models) == 1
    unresolved = loaded.unresolved_models[0]
    assert unresolved.model == "NoteDoc"
    assert unresolved.model_ref == f"{UNRESOLVED_MODULE}:NoteDoc"
    assert unresolved.store == "local" and unresolved.store_path == str(sp)
    assert isinstance(unresolved.error, Exception) and UNRESOLVED_MODULE in str(unresolved.error)


def test_load_runtime_documents_raise_warns_per_unresolved_model_and_does_not_cache_the_gap(tmp_path):
    sp, py, module_path = _store_with_unresolvable_model(tmp_path)
    for _ in range(2):  # twice: a partial load must not be cached as a complete one
        with pytest.warns(UserWarning, match=UNRESOLVED_MODULE) as warned:
            docs = api.load_runtime_documents(sp, py)
        assert docs == []
        message = str(warned[0].message)
        assert f"{UNRESOLVED_MODULE}:NoteDoc" in message and "local" in message and str(sp) in message
    module_path.write_text(_UNRESOLVED_MODELS, encoding="utf-8")  # importable again, same process
    sys.modules.pop(UNRESOLVED_MODULE, None)
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        docs = api.load_runtime_documents(sp, py)
    assert [d.name for d in docs] == ["note"]
    sys.modules.pop(UNRESOLVED_MODULE, None)


def test_load_runtime_documents_default_still_returns_a_list(api_store):
    docs = api.load_runtime_documents(api_store.store, api_store.pythonpath)
    assert isinstance(docs, list) and docs
    skipped = api.load_runtime_documents(api_store.store, api_store.pythonpath, on_invalid="skip")
    assert [d.name for d in skipped.documents] == [d.name for d in docs] and skipped.invalid == []


def _retrack(api_store, path="login.md", force=True):
    return api.track_document_file(api_store.store, "TicketDoc", path, "login", api_store.pythonpath, force=force)


def test_track_force_reindexes_a_document_already_tracked_at_the_same_path(api_store):
    """sldb-ui saves the file and re-tracks it with --force (inbox 20261116-162239)."""
    api_store.write_document("login", {**PAYLOAD, "title": "Edited outside"})
    assert _retrack(api_store).name == "login"
    assert _title(api_store, "login") == "Edited outside"
    report = api.check_store(api_store.store, api_store.root, api_store.pythonpath)
    assert report["ok"], report


def test_track_without_force_still_refuses_a_document_already_tracked(api_store):
    with pytest.raises(SLDBStoreError, match="Doc 'login' already tracked."):
        _retrack(api_store, force=False)


def test_track_force_refuses_a_document_tracked_at_another_path_and_names_both(api_store):
    api_store.write_document("other", PAYLOAD)
    with pytest.raises(SLDBStoreError, match=r"already tracked at 'login\.md', not 'other\.md'"):
        _retrack(api_store, "other.md")
    assert _title(api_store, "login") == "Broken login"


def _index_state(api_store):
    return sorted((str(p), p.read_bytes()) for p in api_store.store.rglob("*.yaml") if p.name != "store.yaml")


def test_track_force_twice_without_changes_is_idempotent(api_store):
    """declare_tracked neither duplicates the path nor rewrites store.yaml."""
    declaration = save_declaration(api_store.store, declare_store(api_store.store, api_store.root))
    before = declaration.read_bytes()
    _retrack(api_store)
    state = _index_state(api_store)
    _retrack(api_store)
    assert _index_state(api_store) == state and declaration.read_bytes() == before
    assert before.count(b"login.md") <= 1
    assert api.check_store(api_store.store, api_store.root, api_store.pythonpath)["ok"]


def _reindex(api_store, **kw):
    return api.track_document_file(api_store.store, "TicketDoc", "login.md", "login", api_store.pythonpath, reindex=True, **kw)


def test_track_reindex_reindexes_a_valid_edited_file(api_store):
    api_store.write_document("login", {**PAYLOAD, "title": "Edited for reindex"})
    assert _reindex(api_store).name == "login"
    assert _title(api_store, "login") == "Edited for reindex"
    assert api.check_store(api_store.store, api_store.root, api_store.pythonpath)["ok"]


def test_track_reindex_of_an_invalid_file_fails_and_leaves_the_index_as_it_was(api_store):
    (api_store.root / "login.md").write_text("---\n: [broken\n---\n\n# nope\n", encoding="utf-8")
    before = _index_state(api_store)
    with pytest.raises((SLDBValidationError, ValidationError)):  # the same error a normal track gives
        _reindex(api_store)
    assert _index_state(api_store) == before
    _retrack(api_store)  # --force still skips the validation


def test_track_reindex_on_an_untracked_document_behaves_as_track(api_store):
    api_store.write_document("fresh", PAYLOAD)
    tracked = api.track_document_file(api_store.store, "TicketDoc", "fresh.md", pythonpath=api_store.pythonpath, reindex=True)
    assert tracked.name == "fresh"


def test_track_reindex_with_force_is_refused_clearly(api_store):
    with pytest.raises(SLDBError, match="--reindex and --force cannot be combined"):
        _reindex(api_store, force=True)


def test_render_model_with_roundtrip_ok_for_a_valid_payload_by_registered_name(api_store):
    import sldb.api.documents as documents

    assert "render_model_with_roundtrip" in documents.__all__
    result = documents.render_model_with_roundtrip("TicketDoc", PAYLOAD, store_path=api_store.store, pythonpath=api_store.pythonpath)
    assert result["ok"] is True
    assert result["differences"] == {}
    assert result["extracted_payload"] == PAYLOAD
    assert "# Broken login" in result["markdown"]


def test_render_model_with_roundtrip_accepts_the_model_class(api_store):
    model_type = api.resolve_model_ref(f"{MODULE}:TicketDoc", api_store.pythonpath)
    result = api.render_model_with_roundtrip(model_type, PAYLOAD)
    assert result["ok"] is True and result["extracted_payload"] == PAYLOAD


def test_render_model_with_roundtrip_reports_differences_and_writes_nothing(api_store):
    before = sorted(p.name for p in api_store.root.glob("*.md"))
    result = api.render_model_with_roundtrip("TicketDoc", {**PAYLOAD, "title": "Broken\nlogin"}, store_path=api_store.store, pythonpath=api_store.pythonpath)
    assert result["ok"] is False
    assert result["differences"] == {"title": {"expected": "Broken\nlogin", "actual": "Broken"}}
    assert result["markdown"].startswith("# Broken\nlogin")
    assert sorted(p.name for p in api_store.root.glob("*.md")) == before


def test_render_model_with_roundtrip_registered_name_needs_the_store():
    with pytest.raises(ValueError, match="store_path"):
        api.render_model_with_roundtrip("TicketDoc", PAYLOAD)
