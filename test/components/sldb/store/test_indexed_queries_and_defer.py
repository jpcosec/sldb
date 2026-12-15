"""Tests for SQLite prefiltered selection, indexed payload accessors, stale_checked_once, and defer_reindex."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

import sldb.api as api
from sldb.stores.build_store import build_store
from sldb.stores.store_declaration import StoreDeclaration, save_declaration
from sldb.core.exceptions import SLDBRuleViolationError
from sldb.store.io import index_documents


def _setup_models(tmp_path: Path) -> str:
    mod_name = "sldb_consultas_test_models"
    sys.modules.pop(mod_name, None)
    (tmp_path / f"{mod_name}.py").write_text(
        "from pydantic import Field\nfrom sldb.models.structured_doc import StructuredNLDoc\n\n"
        "class BaseTask(StructuredNLDoc):\n"
        "    __template__ = '---\\nid: ⸢rev•id⸥\\nstatus: ⸢rev•status⸥\\n---\\n\\n# ⸢rev•title⸥'\n"
        "    id: str = Field(description='Id.')\n"
        "    title: str = Field(description='Title.')\n"
        "    status: str = Field(default='open', description='Status.')\n\n"
        "class SubTask(BaseTask):\n"
        "    pass\n\n"
        "class NoteItem(StructuredNLDoc):\n"
        "    __template__ = '---\\nid: ⸢rev•id⸥\\n---\\n\\n# ⸢rev•title⸥'\n"
        "    id: str = Field(description='Id.')\n"
        "    title: str = Field(description='Title.')\n",
        encoding="utf-8",
    )
    return mod_name


def test_indexed_accessors_and_sqlite_selection(tmp_path: Path):
    mod_name = _setup_models(tmp_path)
    sys.path.insert(0, str(tmp_path))
    try:
        root = tmp_path / "repo"
        root.mkdir()
        store = api.init_store(root).store_path
        api.add_model(store, f"{mod_name}:BaseTask")
        api.add_model(store, f"{mod_name}:SubTask")
        api.add_model(store, f"{mod_name}:NoteItem")

        api.create_document(store, "BaseTask", "tasks/t1.md", {"id": "t1", "title": "Base 1", "status": "open"}, "t1")
        api.create_document(store, "SubTask", "tasks/t2.md", {"id": "t2", "title": "Sub 2", "status": "closed"}, "t2")
        api.create_document(store, "NoteItem", "notes/n1.md", {"id": "n1", "title": "Note 1"}, "n1")

        entries = api.indexed_entries(store)
        assert [(e["model"], e["name"]) for e in entries] == [("BaseTask", "t1"), ("NoteItem", "n1"), ("SubTask", "t2")]

        one = api.indexed_payload(store, "SubTask", "t2")
        assert one is not None and one["payload"] is not None and one["payload"]["status"] == "closed"

        family = api.indexed_payloads(store, "BaseTask")
        assert [(r["model"], r["name"], r["payload"]["title"]) for r in family] == [
            ("BaseTask", "t1", "Base 1"),
            ("SubTask", "t2", "Sub 2"),
        ]

        rows = api.select_documents(store, {"path_glob": "tasks/*.md", "model": "BaseTask"})
        assert [r["export_id"] for r in rows] == ["BaseTask:t1", "SubTask:t2"]
        assert api.select_documents(store, {"ref": "t2"}, expect="one")[0]["export_id"] == "SubTask:t2"
        assert api.select_documents(store, {"prefix": "t", "path_glob": "tasks/*.md"})[0]["name"] == "t1"
        assert index_documents.query_rows(store, path_prefix="notes/") == [("NoteItem", "n1", "notes/n1.md")]
    finally:
        sys.path.remove(str(tmp_path))


def test_defer_reindex_transaction_and_rollback(tmp_path: Path):
    mod_name = _setup_models(tmp_path)
    sys.path.insert(0, str(tmp_path))
    try:
        root = tmp_path / "repo"
        root.mkdir()
        store = api.init_store(root).store_path
        api.add_model(store, f"{mod_name}:BaseTask")
        api.add_model(store, "sldb.models.rule_doc:RuleDoc")
        api.create_document(
            store,
            "RuleDoc",
            "rules/must-have-status.md",
            {"title": "status", "subject": "model <= BaseTask", "condition": 'status != "bad"', "severity": "error", "moment": "on_write"},
            "must-have-status",
        )

        with api.transaction(store, defer_reindex=True) as tx:
            tx.create("BaseTask", "t1", {"id": "t1", "title": "Good", "status": "open"}, "tasks/t1.md")
            tx.create("BaseTask", "t2", {"id": "t2", "title": "Also good", "status": "closed"}, "tasks/t2.md")
        assert {r["name"] for r in api.indexed_payloads(store, "BaseTask")} == {"t1", "t2"}

        with pytest.raises(SLDBRuleViolationError):
            with api.transaction(store, defer_reindex=True) as tx:
                tx.create("BaseTask", "t3", {"id": "t3", "title": "Third", "status": "open"}, "tasks/t3.md")
                tx.create("BaseTask", "t4", {"id": "t4", "title": "Bad", "status": "bad"}, "tasks/t4.md")
        assert not (root / "tasks/t3.md").exists()
        assert not (root / "tasks/t4.md").exists()
    finally:
        sys.path.remove(str(tmp_path))


def test_stale_checked_once_runs_scan_once(tmp_path: Path, monkeypatch):
    mod_name = _setup_models(tmp_path)
    sys.path.insert(0, str(tmp_path))
    try:
        root = tmp_path / "repo"
        root.mkdir()
        store = api.init_store(root).store_path
        api.add_model(store, f"{mod_name}:NoteItem")
        api.create_document(store, "NoteItem", "notes/n1.md", {"id": "n1", "title": "N1"}, "n1")

        import sldb.stores.stale_refresh as sr

        calls = 0
        orig = sr.refresh_stale

        def counted(sp, rt, pp=None):
            nonlocal calls
            calls += 1
            return orig(sp, rt, pp)

        monkeypatch.setattr(sr, "refresh_stale", counted)
        with api.stale_checked_once(store):
            api.open_store(store, mode="readonly")
            api.open_store(store, mode="readonly")
            api.open_store(store, mode="readonly")
        assert calls == 1
    finally:
        sys.path.remove(str(tmp_path))


def test_build_store_deferred_tracks_all_files(tmp_path: Path):
    mod_name = _setup_models(tmp_path)
    sys.path.insert(0, str(tmp_path))
    try:
        root = tmp_path / "repo"
        root.mkdir()
        store = api.init_store(root).store_path
        api.add_model(store, f"{mod_name}:NoteItem")
        (root / "notes").mkdir()
        for i in range(5):
            (root / "notes" / f"n{i}.md").write_text(f"---\nid: n{i}\n---\n\n# Note {i}\n", encoding="utf-8")
        decl = StoreDeclaration.model_validate(
            {
                "version": 1,
                "models": [{"name": "NoteItem", "model_ref": f"{mod_name}:NoteItem"}],
                "include": [{"model": "NoteItem", "glob": "notes/*.md"}],
            }
        )
        save_declaration(store, decl)
        report = build_store(store)
        assert sorted(report["tracked"]) == [f"notes/n{i}.md" for i in range(5)]
        assert len(api.indexed_payloads(store, "NoteItem")) == 5
    finally:
        sys.path.remove(str(tmp_path))
