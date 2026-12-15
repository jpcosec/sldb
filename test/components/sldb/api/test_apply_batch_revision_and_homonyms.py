"""`apply_batch` guarded by the revision a read exposes (`doc_version`), and a bare name two
models track refused instead of resolved to the first homonym (pedido de graph_ui)."""

from __future__ import annotations

import sys
from types import SimpleNamespace

import pytest

import sldb.api as api
from sldb.runtime.validation import render_model_markdown

import importlib.util as _ilu
from pathlib import Path as _P

_spec = _ilu.spec_from_file_location("_api_test_conftest", _P(__file__).with_name("conftest.py"))
_conftest = _ilu.module_from_spec(_spec)
_spec.loader.exec_module(_conftest)
MODULE, PAYLOAD = _conftest.MODULE, _conftest.PAYLOAD

SECOND = "sldb_api_test_models_second"


def test_expected_version_is_the_revision_doc_version_reads(api_store):
    version = api.doc_version(SimpleNamespace(store_path=api_store.store, model_name="TicketDoc", name="login"))
    assert version
    edited = {**PAYLOAD, "status": "closed"}
    api.apply_batch(api_store.store, [{"id": "login", "action": "update", "payload": edited, "expected_version": version}], api_store.pythonpath)
    with pytest.raises(api.ConflictError):
        api.apply_batch(api_store.store, [{"id": "login", "action": "update", "payload": PAYLOAD, "expected_version": version}], api_store.pythonpath)


def test_a_bare_name_two_models_track_is_refused_and_model_slash_name_resolves(api_store):
    (api_store.root.parent / f"{SECOND}.py").write_text(f"from {MODULE} import TicketDoc\n\n\nclass BugDoc(TicketDoc):\n    pass\n", encoding="utf-8")
    try:
        api.add_model(api_store.store, f"{SECOND}:BugDoc", api_store.pythonpath)
        bug_type = api.resolve_model_ref(f"{SECOND}:BugDoc", api_store.pythonpath)
        path = api_store.root / "bugs" / "login.md"
        path.parent.mkdir()
        path.write_text(render_model_markdown(bug_type, PAYLOAD) + "\n", encoding="utf-8")
        api.track_document_file(api_store.store, "BugDoc", path, "login", api_store.pythonpath)
        edited = {**PAYLOAD, "title": "Only the bug"}
        with pytest.raises(api.SLDBValidationError, match="Model/name"):
            api.apply_batch(api_store.store, [{"id": "login", "action": "update", "payload": edited}], api_store.pythonpath)
        api.apply_batch(api_store.store, [{"id": "BugDoc/login", "action": "update", "payload": edited}], api_store.pythonpath)
        assert "Only the bug" in path.read_text(encoding="utf-8")
        assert "Only the bug" not in (api_store.root / "login.md").read_text(encoding="utf-8")
    finally:
        sys.modules.pop(SECOND, None)


def _doc(api_store):
    return SimpleNamespace(store_path=api_store.store, model_name="TicketDoc", name="login")


def test_doc_version_refreshes_a_document_edited_outside_the_api(api_store):
    before = api.doc_version(_doc(api_store))
    api_store.write_document("login", {**PAYLOAD, "status": "closed"})
    version = api.doc_version(_doc(api_store))
    assert version and version != before
    api.apply_batch(api_store.store, [{"id": "login", "action": "update", "payload": {**PAYLOAD, "title": "After the hand edit"}, "expected_version": version}], api_store.pythonpath)


def test_doc_version_of_an_unchanged_document_reads_and_reindexes_nothing(api_store, monkeypatch):
    import sldb.api.stores.stale_scan as stale_scan
    import sldb.api.stores.update_store_indexes as update_indexes

    calls = {"reads": 0, "refreshes": 0}
    real_read = stale_scan.read_source_text

    def counting_read(path):
        calls["reads"] += 1
        return real_read(path)

    def counting_refresh(*args, **kwargs):
        calls["refreshes"] += 1
        raise AssertionError("an unchanged document must not be re-indexed")

    monkeypatch.setattr(stale_scan, "read_source_text", counting_read)
    monkeypatch.setattr(update_indexes, "refresh_documents", counting_refresh)
    assert api.doc_version(_doc(api_store))
    assert calls == {"reads": 0, "refreshes": 0}


def test_sldb_api_exports_what_graph_ui_imported_from_internals():
    from sldb.core.exceptions import SLDBStoreError, SLDBValidationError
    from sldb.models.relation_doc import RelationDoc

    assert api.SLDBStoreError is SLDBStoreError and api.SLDBValidationError is SLDBValidationError
    assert api.RelationDoc is RelationDoc and callable(api.doc_version)
