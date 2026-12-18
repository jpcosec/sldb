"""`__hooks__` on a model and `sldb.api.hooks_due`: the store's events say which hooks fire.

A note created as `unclear` fires its triage hook with its subject filled; one created as
`alert` does not; a cursor gives each firing once; a malformed declaration is refused.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

import sldb.api as api
from sldb.store.edge_index.model_hooks import hooks_of
from sldb.store.io import invalidate_index_cache
from sldb.store.runtime_cache import invalidate_runtime_cache

MODULE = "sldb_hooks_models"
MODELS = '''from pydantic import Field
from sldb.models.structured_doc import StructuredNLDoc


class Note(StructuredNLDoc):
    __template__ = "---\\\\nkind: ⸢rev•kind⸥\\\\n---\\\\n\\\\n# ⸢rev•title⸥"
    __hooks__ = [{"name": "triage", "on": ["create"], "when": 'kind = "unclear"', "run": "deskops triage {subject}"},
                 {"name": "forget", "on": "delete", "run": "echo {name} gone"},
                 {"name": "touched", "on": ["update"], "run": "echo {name} touched"}]
    title: str = Field(description="Title.")
    kind: str = Field(description="unclear, suggestion or alert.")
'''


@pytest.fixture
def store(tmp_path: Path):
    sys.modules.pop(MODULE, None)
    (tmp_path / f"{MODULE}.py").write_text(MODELS, encoding="utf-8")
    root = tmp_path / "world"
    root.mkdir()
    store = api.init_store(root).store_path
    api.add_model(store, f"{MODULE}:Note", str(tmp_path))
    yield store, root, str(tmp_path)
    sys.modules.pop(MODULE, None)
    invalidate_index_cache()
    invalidate_runtime_cache()


def test_a_created_document_fires_the_hook_whose_condition_holds_once(store):
    store_path, root, py = store
    cursor = api.hooks_due(store_path, pythonpath=py)["cursor"]
    api.apply_batch(store_path, [{"id": "n1", "action": "create", "model": "Note", "path": "notes/n1.md", "payload": {"title": "N1", "kind": "unclear"}},
                                 {"id": "n2", "action": "create", "model": "Note", "path": "notes/n2.md", "payload": {"title": "N2", "kind": "alert"}}], py)
    answer = api.hooks_due(store_path, desde=cursor, pythonpath=py)
    assert [(f["hook"], f["subject"], f["run"]) for f in answer["firings"]] == [("triage", "Note:n1", "deskops triage Note:n1")]
    assert api.hooks_due(store_path, desde=answer["cursor"], pythonpath=py)["firings"] == []


def test_a_direct_create_and_update_fire_their_hooks(store):
    """`create_document` and `save_document_payload` leave only a provenance stamp: its `via`
    says create or update, so the hooks fire (`sldb docs create`/`docs update` go this way)."""
    store_path, root, py = store
    cursor = api.hooks_due(store_path, pythonpath=py)["cursor"]
    api.create_document(store_path, "Note", root / "notes" / "n4.md", {"title": "N4", "kind": "unclear"}, name="n4", pythonpath=py)
    created = api.hooks_due(store_path, desde=cursor, pythonpath=py)
    assert [(f["hook"], f["type"]) for f in created["firings"]] == [("triage", "sldb.document.create")]
    api.save_document_payload(store_path, "Note", "n4", {"title": "N4 bis", "kind": "unclear"}, pythonpath=py)
    updated = api.hooks_due(store_path, desde=created["cursor"], pythonpath=py)
    assert [(f["hook"], f["type"]) for f in updated["firings"]] == [("touched", "sldb.document.update")]


def test_a_hook_without_condition_fires_on_delete(store):
    store_path, root, py = store
    api.apply_batch(store_path, [{"id": "n3", "action": "create", "model": "Note", "path": "notes/n3.md", "payload": {"title": "N3", "kind": "alert"}}], py)
    cursor = api.hooks_due(store_path, pythonpath=py)["cursor"]
    api.apply_batch(store_path, [{"id": "n3", "action": "delete", "model": "Note"}], py)
    assert [(f["hook"], f["run"]) for f in api.hooks_due(store_path, desde=cursor, pythonpath=py)["firings"]] == [("forget", "echo n3 gone")]


def test_a_malformed_declaration_is_refused():
    class Bad:
        __hooks__ = [{"name": "x", "on": "explode", "run": "y"}]

    with pytest.raises(ValueError, match="'on' takes"):
        hooks_of(Bad)
