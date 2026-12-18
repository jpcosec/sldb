"""`retire_document` / `sldb docs retire`: deleting on purpose, with a reason.

A document another document's field names is not deleted (nothing changes); one that nothing
declares a reference to is deleted through the write journal, and `events` reports the deletion
with its reason.
"""

from __future__ import annotations

import json

import pytest

import sldb.api as api
from sldb.cli import main as cli_main
from sldb.core.exceptions import SLDBDocumentTargetError, SLDBValidationError
from test_edges_to_any_address import World, world  # noqa: F401


def _names(world: World) -> set[str]:
    return {row["name"] for row in api.select_documents(world.store, {"model": "Spec"})}


def test_a_document_a_field_still_names_is_not_retired_and_nothing_changes(world):
    world.relation("owners", "Spec:a", "Spec:b")
    with pytest.raises(SLDBDocumentTargetError, match="still referenced by RelationDoc:owners"):
        api.retire_document(world.store, "Spec:b", "obsolete", world.py)
    assert _names(world) == {"a", "b"} and (world.root / "b.md").exists()


def test_a_retirement_needs_a_reason(world):
    with pytest.raises(SLDBValidationError, match="reason"):
        api.retire_document(world.store, "Spec:a", "  ", world.py)


def test_a_retired_document_is_gone_and_the_event_carries_the_reason(world):
    cursor = api.events(world.store)["cursor"]
    report = api.retire_document(world.store, "Spec:a", "duplicated by b", world.py)
    assert (report.document, report.path, report.reason) == ("Spec:a", "a.md", "duplicated by b") and report.batch_id
    assert _names(world) == {"b"} and not (world.root / "a.md").exists()
    [event] = [e for e in api.events(world.store, desde=cursor)["events"] if e["subject"] == "Spec:a"]
    assert event["type"] == "sldb.document.delete" and event["data"]["reason"] == "duplicated by b"


def test_the_cli_retires_and_reports_as_json(world, capsys):
    assert cli_main(["docs", "retire", "Spec:a", "--reason", "gone", "--store", str(world.store), "--pythonpath", world.py, "--format", "json"]) == 0
    assert json.loads(capsys.readouterr().out)["reason"] == "gone"
    assert _names(world) == {"b"}
