"""`stores add --replace` keeps the declaration and the index on the new path, and a missing
`Model:name` document is not reported as an unknown linked store."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest
import yaml

import sldb.api as api
from sldb.store.io import invalidate_index_cache, load_store_index

MODULE = "sldb_link_ref_models"
MODELS = '''from pydantic import Field
from sldb.models.structured_doc import StructuredNLDoc


class Note(StructuredNLDoc):
    __template__ = "# ⸢rev•title⸥"
    title: str = Field(description="Title.")
'''


def _store(base: Path, name: str) -> Path:
    (base / name).mkdir()
    return api.init_store(base / name).store_path


@pytest.fixture
def stores(tmp_path: Path):
    sys.modules.pop(MODULE, None)
    (tmp_path / f"{MODULE}.py").write_text(MODELS, encoding="utf-8")
    main = _store(tmp_path, "main")
    api.add_model(main, f"{MODULE}:Note", str(tmp_path))
    yield main, _store(tmp_path, "old"), _store(tmp_path, "new")
    sys.modules.pop(MODULE, None)
    invalidate_index_cache()


def test_replacing_a_link_updates_the_declaration_and_the_index(stores):
    main, old, new = stores
    api.link_store(main, old, "dep")
    api.link_store(main, new, "dep", replace=True)
    declared = yaml.safe_load((main / "store.yaml").read_text(encoding="utf-8"))["links"]
    assert [(link["name"], link["path"]) for link in declared] == [("dep", "../new/.sldb")]
    assert [(s.name, s.path) for s in load_store_index(main).stores] == [("dep", "../new/.sldb")]


def test_a_missing_document_of_a_registered_model_is_not_an_unknown_store(stores):
    main, _, _ = stores
    status = api.doc_status(main, "Note:ghost")
    assert status.status == "missing" and "linked store" not in (status.detail or "")


def test_an_undeclared_alias_is_still_named(stores):
    main, _, _ = stores
    status = api.doc_status(main, "nowhere:ghost")
    assert status.status == "link-missing" and "nowhere" in status.detail
