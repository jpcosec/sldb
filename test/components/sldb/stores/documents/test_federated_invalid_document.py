"""`find --global` (and the other federated record reads) skip a document its model
rejects in a linked store instead of aborting the whole read: the valid documents of
every store come back, a warning per rejected document names its store, path and
model on stderr, and the local read without `--global` still fails."""

from __future__ import annotations

import json
import sys

import pytest

import sldb.api as api
from sldb.cli import main as cli_main
from sldb.store.runtime_cache import invalidate_runtime_cache

MODULE = "sldb_doc_federated_invalid_models"
_MODELS = '''from pydantic import Field, field_validator
from sldb.models.structured_doc import StructuredNLDoc


class Memo(StructuredNLDoc):
    __template__ = """---
status: ⸢rev•status⸥
---

# ⸢rev•title⸥
"""
    title: str = Field(description="Title.")
    status: str = Field(description="Status.")

    @field_validator("status")
    @classmethod
    def _known(cls, value):
        if value == "bad":
            raise ValueError("status bad is not a status")
        return value
'''


@pytest.fixture
def federated_world(tmp_path, monkeypatch):
    """Store A (`federatedterm-local`) links store B (`federatedterm-remote` valid, `federatedterm-bad` edited
    by hand into a status its model rejects)."""
    monkeypatch.setenv("SLDB_TRUST_CHAIN", "1")
    py = str(tmp_path)
    (tmp_path / f"{MODULE}.py").write_text(_MODELS, encoding="utf-8")
    sys.modules.pop(MODULE, None)
    invalidate_runtime_cache()
    sys.path.insert(0, py)
    try:
        root_a, root_b = tmp_path / "a", tmp_path / "b"
        root_a.mkdir(), root_b.mkdir()
        store_a = api.init_store(root_a).store_path
        store_b = api.init_store(root_b).store_path
        for store in (store_a, store_b):
            api.add_model(store, f"{MODULE}:Memo", py)
        api.create_document(store_a, "Memo", root_a / "federatedterm-local.md",
                            {"title": "federatedterm local", "status": "open"}, "federatedterm-local", py)
        api.create_document(store_b, "Memo", root_b / "federatedterm-remote.md",
                            {"title": "federatedterm remote", "status": "open"}, "federatedterm-remote", py)
        api.create_document(store_b, "Memo", root_b / "federatedterm-bad.md",
                            {"title": "federatedterm bad", "status": "open"}, "federatedterm-bad", py)
        bad = root_b / "federatedterm-bad.md"
        bad.write_text(bad.read_text(encoding="utf-8").replace("status: open", "status: bad"), encoding="utf-8")
        api.link_store(store_a, store_b, "b")
        invalidate_runtime_cache()
        yield root_a, root_b, store_a, store_b, py
    finally:
        sys.path.remove(py)
        sys.modules.pop(MODULE, None)


def _warned_about_invalid(captured_err: str) -> None:
    assert "federatedterm-bad.md" in captured_err  # its path
    assert "Memo" in captured_err  # its model
    assert "store 'b'" in captured_err  # its store (the link name)


def test_find_global_skips_the_invalid_document_of_a_linked_store(federated_world, capsys):
    _, _, store_a, _, py = federated_world
    capsys.readouterr()
    assert cli_main(["find", "federatedterm", "--global", "--type", "doc",
                     "--store", str(store_a), "--pythonpath", py, "--format", "json"]) == 0
    captured = capsys.readouterr()
    results = json.loads(captured.out)["results"]
    assert {r["doc"] for r in results} == {"federatedterm-local", "federatedterm-remote"}
    _warned_about_invalid(captured.err)


def test_sections_find_global_skips_the_invalid_document_of_a_linked_store(federated_world, capsys):
    _, _, store_a, _, py = federated_world
    capsys.readouterr()
    # rc depends on whether sections matched; what matters is that it did not abort.
    cli_main(["sections", "find", "federatedterm", "--global",
              "--store", str(store_a), "--pythonpath", py, "--format", "json"])
    captured = capsys.readouterr()
    assert "federatedterm-bad" not in captured.out
    _warned_about_invalid(captured.err)


def test_fields_query_global_skips_the_invalid_document_of_a_linked_store(federated_world, capsys):
    _, _, store_a, _, py = federated_world
    capsys.readouterr()
    assert cli_main(["fields", "query", "status", "--global",
                     "--store", str(store_a), "--pythonpath", py, "--format", "json"]) == 0
    captured = capsys.readouterr()
    rows = json.loads(captured.out)["results"]
    assert {row["doc"] for row in rows} == {"federatedterm-local", "federatedterm-remote"}
    _warned_about_invalid(captured.err)


def test_find_without_global_still_fails_on_the_invalid_local_document(federated_world, capsys):
    _, _, _, store_b, py = federated_world
    capsys.readouterr()
    with pytest.raises(SystemExit):
        cli_main(["find", "federatedterm", "--store", str(store_b), "--pythonpath", py, "--format", "json"])
