"""`sldb.api.events` (phase 1 of docs/architecture/write-event-stream.md): the write
journal, the provenance stamp and the git range since a cursor, merged as CloudEvents
envelopes — and a cursor from which nothing repeats.
"""

from __future__ import annotations

import subprocess

import pytest

import sldb.api as api
from pydantic import ValidationError

from sldb.core.exceptions import SLDBDocumentTargetError, SLDBValidationError

from .conftest import PAYLOAD


def _git(root, *args: str) -> str:
    done = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True, check=True)
    return done.stdout.strip()


def _commit(root, path, message: str) -> str:
    _git(root, "add", "--", path)
    _git(root, "commit", "-q", "-m", message, "--", path)
    return _git(root, "rev-parse", "HEAD")


@pytest.fixture
def git_store(api_store):
    """The synthetic `api_store` inside its own git repository, with a first commit."""
    _git(api_store.root, "init", "-q")
    _git(api_store.root, "config", "user.email", "jp@example.invalid")
    _git(api_store.root, "config", "user.name", "JP")
    _git(api_store.root, "config", "commit.gpgsign", "false")
    _git(api_store.root, "add", "-A")
    _git(api_store.root, "commit", "-q", "-m", "inicial")
    return api_store


def test_events_merge_api_hand_committed_and_pulled_writes_in_order(git_store):
    baseline = api.events(git_store.store)
    assert baseline["events"] == []  # tracked by hand: no journal, no stamp, HEAD fixed

    api.create_document(git_store.store, "TicketDoc", git_store.root / "from-api.md",
                        {**PAYLOAD, "title": "Por la API"}, "from-api", git_store.pythonpath, actor="human:jp")

    hand = git_store.write_document("hand", {**PAYLOAD, "title": "A mano"})
    api.track_document_file(git_store.store, "TicketDoc", hand, "hand", git_store.pythonpath)
    hand.write_text(hand.read_text(encoding="utf-8").replace("A mano", "Editado a mano"), encoding="utf-8")
    hand_commit = _commit(git_store.root, "hand.md", "edición a mano")

    pulled_doc = git_store.write_document("pulled", {**PAYLOAD, "title": "Del pull"})
    api.track_document_file(git_store.store, "TicketDoc", pulled_doc, "pulled", git_store.pythonpath)
    pulled_commit = _commit(git_store.root, "pulled.md", "llega por pull")

    result = api.events(git_store.store, desde=baseline["cursor"])
    events = result["events"]
    assert [(e["source"], e["subject"]) for e in events] == [
        ("provenance", "TicketDoc:from-api"),
        ("git", "TicketDoc:hand"),
        ("git", "TicketDoc:pulled"),
    ]
    assert all(set(e) == {"id", "source", "type", "time", "subject", "data"} for e in events)
    assert all(e["type"] == f"sldb.document.{e['data']['action'] or 'write'}" for e in events)
    assert events[0]["data"]["by"] == "human:jp" and events[0]["time"]
    assert events[1]["data"] == {**events[1]["data"], "commit": hand_commit, "by": None}
    assert events[2]["data"]["commit"] == pulled_commit
    assert len({e["id"] for e in events}) == 3

    again = api.events(git_store.store, desde=result["cursor"])
    assert again["events"] == []


def test_events_reports_an_apply_batch_from_the_journal_once(git_store):
    baseline = api.events(git_store.store)
    api.apply_batch(git_store.store, [{"id": "batched", "action": "create", "model": "TicketDoc",
                                       "payload": {**PAYLOAD, "title": "Batched"}}], git_store.pythonpath)
    result = api.events(git_store.store, desde=baseline["cursor"])
    (event,) = result["events"]
    assert (event["source"], event["type"], event["subject"]) == ("write_journal", "sldb.document.create", "TicketDoc:batched")
    assert event["data"]["batch_id"] and event["data"]["action"] == "create"
    assert api.events(git_store.store, desde=result["cursor"])["events"] == []


def test_events_without_cursor_replays_journal_and_provenance_but_not_git(git_store):
    api.save_document_payload(git_store.store, "TicketDoc", "login", {**PAYLOAD, "title": "Firmado"},
                              git_store.pythonpath, actor="human:jp")
    _commit(git_store.root, "login.md", "se commitea la firma")
    result = api.events(git_store.store)
    assert [(e["source"], e["subject"]) for e in result["events"]] == [("provenance", "TicketDoc:login")]
    assert api.events(git_store.store, desde=result["cursor"])["events"] == []


def test_events_rejects_a_malformed_cursor(git_store):
    with pytest.raises(SLDBValidationError):
        api.events(git_store.store, desde="no-es-un-cursor")


def _declare_subscription(git_store, name: str, **fields) -> None:
    """Register `SubscriptionDoc` (once) and declare one subscription document in the store."""
    if not getattr(git_store, "_subscription_registered", False):
        api.add_model(git_store.store, "sldb.models.subscription_doc:SubscriptionDoc", git_store.pythonpath)
        git_store._subscription_registered = True
    payload = {"title": name, "name": name, "model": "", "where": "", "event_types": [], "listener": "", **fields}
    api.create_document(git_store.store, "SubscriptionDoc", git_store.root / f"{name}.md", payload, name, git_store.pythonpath)


def test_a_declared_subscription_filters_by_model_and_action(git_store):
    baseline = api.events(git_store.store)
    _declare_subscription(git_store, "tickets-create", model="TicketDoc", event_types=["sldb.document.create"], listener="qa:turno")
    api.apply_batch(git_store.store, [{"id": "batched", "action": "create", "model": "TicketDoc",
                                       "payload": {**PAYLOAD, "title": "Batched"}}], git_store.pythonpath)
    api.apply_batch(git_store.store, [{"id": "batched", "action": "update", "model": "TicketDoc",
                                       "payload": {**PAYLOAD, "title": "Editado"}}], git_store.pythonpath)
    api.save_document_payload(git_store.store, "TicketDoc", "login", {**PAYLOAD, "title": "Firmado"},
                              git_store.pythonpath, actor="human:jp")
    result = api.events(git_store.store, desde=baseline["cursor"], suscripcion="tickets-create")
    assert [(e["subject"], e["data"]["action"]) for e in result["events"]] == [("TicketDoc:batched", "create")]
    assert api.events(git_store.store, desde=result["cursor"], suscripcion="tickets-create")["events"] == []
    by_ref = api.events(git_store.store, desde=baseline["cursor"], suscripcion="SubscriptionDoc:tickets-create")
    assert by_ref["events"] == result["events"]


def test_subscription_instance_where_and_unknown_name(git_store):
    baseline = api.events(git_store.store)
    api.apply_batch(git_store.store, [
        {"id": "opened", "action": "create", "model": "TicketDoc", "payload": PAYLOAD},
        {"id": "closed", "action": "create", "model": "TicketDoc", "payload": {**PAYLOAD, "status": "closed"}},
    ], git_store.pythonpath)
    sub = api.SubscriptionDoc(title="open", name="open-tickets", model="TicketDoc", where='status = "open"', listener="qa:turno")
    result = api.events(git_store.store, desde=baseline["cursor"], suscripcion=sub)
    assert [e["subject"] for e in result["events"]] == ["TicketDoc:opened"]
    by_action = api.events(git_store.store, desde=baseline["cursor"],
                           suscripcion={"model": "TicketDoc", "event_types": ["create"], "where": 'action = "create"'})
    assert [e["subject"] for e in by_action["events"]] == ["TicketDoc:opened", "TicketDoc:closed"]
    with pytest.raises(SLDBDocumentTargetError):
        api.events(git_store.store, desde=baseline["cursor"], suscripcion="no-declarada")


def test_subscription_doc_validates_where_and_event_types():
    with pytest.raises(ValidationError):
        api.SubscriptionDoc(title="x", name="x", where="status =")
    with pytest.raises(ValidationError):
        api.SubscriptionDoc(title="x", name="x", event_types=["explode"])
    assert api.SubscriptionDoc(title="x", name="x", event_types=["sldb.document.move"]).event_types == ["move"]
