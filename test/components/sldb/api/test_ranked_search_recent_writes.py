"""Public-API gaps (IR01 capabilities 4, 9, 10): ranked `search`, `recent_writes`,
and `store_hash` as an atomic precondition of a write.
"""

from __future__ import annotations

import pytest

import sldb.api as api
from sldb.stores.documents.records import SearchRecord, ranked_search_records
from sldb.core.exceptions import ConflictError

from .conftest import PAYLOAD


def _record(name: str, physical: list[str]) -> SearchRecord:
    return SearchRecord(kind="doc", store_name="s", name=name, physical=physical, semantic=[], payload={})


# --- 4: search scores and orders by relevance ---------------------------------

def test_ranked_search_orders_exact_then_prefix_then_word_then_substring():
    records = [
        _record("substring", ["xloginx"]),
        _record("exact", ["login"]),
        _record("prefix", ["login page"]),
        _record("word", ["broken login"]),
    ]
    ranked = ranked_search_records(records, "login", "physical")
    assert [r.name for r in ranked] == ["exact", "prefix", "word", "substring"]
    assert [r.score for r in ranked] == sorted((r.score for r in ranked), reverse=True)
    assert ranked[0].score == 1.0


def test_search_api_ranks_and_carries_the_score(api_store):
    api.create_document(api_store.store, "TicketDoc", api_store.root / "exact.md", {**PAYLOAD, "title": "login"}, "exact", api_store.pythonpath)
    results = api.search(api_store.store, "login", pythonpath=api_store.pythonpath)["results"]
    titles = [r["title"] for r in results]
    assert titles.index("login") < titles.index("Broken login")
    scores = [r["score"] for r in results]
    assert scores == sorted(scores, reverse=True)


def test_search_api_unranked_keeps_store_order_without_scores(api_store):
    results = api.search(api_store.store, "login", pythonpath=api_store.pythonpath, ranked=False)["results"]
    assert results and all("score" not in r for r in results)


# --- 9: recent writes with date and provenance --------------------------------

def test_recent_writes_is_empty_without_write_evidence(api_store):
    assert api.recent_writes(api_store.store) == []  # tracked by hand: no stamp, no batch


def test_recent_writes_reports_a_direct_save_with_who_and_when(api_store):
    api.save_document_payload(api_store.store, "TicketDoc", "login", {**PAYLOAD, "title": "Signed"}, api_store.pythonpath, actor="human:jp")
    (entry,) = api.recent_writes(api_store.store)
    assert (entry["model"], entry["name"], entry["by"], entry["via"], entry["source"]) == (
        "TicketDoc", "login", "human:jp", "save_document_payload", "provenance")
    assert entry["at"] and entry["after_hash"]


def test_recent_writes_reports_a_batch_once_from_the_journal(api_store):
    api.apply_batch(api_store.store, [{"id": "batched", "action": "create", "model": "TicketDoc",
                                        "payload": {**PAYLOAD, "title": "Batched"}}], api_store.pythonpath)
    entries = [e for e in api.recent_writes(api_store.store) if e["name"] == "batched"]
    assert len(entries) == 1  # the journal event, not the provenance stamp the batch also left
    (entry,) = entries
    assert (entry["source"], entry["action"], entry["via"]) == ("write_journal", "create", "apply_batch")
    assert entry["batch_id"] and entry["at"] and entry["after_hash"]


def test_recent_writes_since_and_limit(api_store):
    api.save_document_payload(api_store.store, "TicketDoc", "login", {**PAYLOAD, "title": "Signed"}, api_store.pythonpath, actor="human:jp")
    assert api.recent_writes(api_store.store, since="2999-01-01") == []
    assert len(api.recent_writes(api_store.store, limit=1)) == 1


# --- 10: store_hash as an atomic write precondition ---------------------------

def test_save_with_stale_store_hash_writes_nothing(api_store):
    stale = api.store_fingerprint(api_store.store).store_hash
    api.save_document_payload(api_store.store, "TicketDoc", "login", {**PAYLOAD, "title": "First"}, api_store.pythonpath)
    before = api.store_fingerprint(api_store.store).store_hash
    assert before != stale
    with pytest.raises(ConflictError):
        api.save_document_payload(api_store.store, "TicketDoc", "login", {**PAYLOAD, "title": "Second"},
                                  api_store.pythonpath, expected_store_hash=stale)
    assert api.store_fingerprint(api_store.store).store_hash == before


def test_save_with_current_store_hash_goes_through(api_store):
    current = api.store_fingerprint(api_store.store).store_hash
    api.save_document_payload(api_store.store, "TicketDoc", "login", {**PAYLOAD, "title": "Guarded"},
                              api_store.pythonpath, expected_store_hash=current)
    assert api.store_fingerprint(api_store.store).store_hash != current


def test_create_with_stale_store_hash_writes_no_file(api_store):
    target = api_store.root / "nope.md"
    with pytest.raises(ConflictError):
        api.create_document(api_store.store, "TicketDoc", target, PAYLOAD, "nope", api_store.pythonpath,
                            expected_store_hash="0" * 64)
    assert not target.exists()


def test_apply_batch_with_stale_store_hash_applies_nothing(api_store):
    before = api.store_fingerprint(api_store.store).store_hash
    with pytest.raises(ConflictError):
        api.apply_batch(api_store.store, [{"id": "login", "action": "update", "payload": {**PAYLOAD, "title": "Nope"}}],
                        api_store.pythonpath, expected_store_hash="0" * 64)
    assert api.store_fingerprint(api_store.store).store_hash == before
    api.apply_batch(api_store.store, [{"id": "login", "action": "update", "payload": {**PAYLOAD, "title": "Yep"}}],
                    api_store.pythonpath, expected_store_hash=before)
    assert api.store_fingerprint(api_store.store).store_hash != before


def test_transaction_with_stale_store_hash_refuses_to_open(api_store):
    with pytest.raises(ConflictError):
        with api.transaction(api_store.store, api_store.pythonpath, expected_store_hash="0" * 64):
            pass  # never reached
