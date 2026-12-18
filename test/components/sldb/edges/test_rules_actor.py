"""`actor()` in the rules language: who writes or takes the transition.

"Only the owner accepts" is `status != "accepted" or actor() = owner`: the owner's write passes,
another actor's is refused, whether the actor comes as `actor=` or from the process
(`--actor`, `SLDB_ACTOR`).
"""

from __future__ import annotations

import pytest

import sldb.api as api
from sldb.store.actor import acting_as, current_actor
from sldb.core.rules_language.predicate_parser import parse_predicate
from sldb.core.exceptions import SLDBError
from test_edges_to_any_address import World, world  # noqa: F401

RULE = {"title": "owner accepts", "subject": "model <= Spec", "condition": 'title != "ACCEPTED" or actor() = owner',
        "severity": "error", "moment": "on_write", "message": "only the owner accepts"}


def _ruled(world: World) -> World:
    api.add_model(world.store, "sldb.models.rule_doc:RuleDoc", world.py)
    world.create("RuleDoc", "owner-accepts", RULE)
    return world


def test_actor_is_a_term_of_the_language():
    assert "actor" in repr(parse_predicate("actor() = owner"))
    with acting_as("bea"):
        assert current_actor() == "bea"
    assert current_actor("ana") == "ana"


def test_the_owner_accepts_and_another_actor_is_refused(world):
    _ruled(world)
    api.save_document_payload(world.store, "Spec", "a", {"title": "ACCEPTED", "owner": "ana"}, world.py, actor="ana")
    with pytest.raises(SLDBError, match="only the owner accepts"):
        api.save_document_payload(world.store, "Spec", "b", {"title": "ACCEPTED", "owner": "bea"}, world.py, actor="ana")


def test_the_process_actor_counts_as_the_cli_actor_does(world, monkeypatch):
    _ruled(world)
    monkeypatch.setenv("SLDB_ACTOR", "bea")
    api.save_document_payload(world.store, "Spec", "b", {"title": "ACCEPTED", "owner": "bea"}, world.py)
    with pytest.raises(SLDBError, match="only the owner accepts"):
        api.save_document_payload(world.store, "Spec", "a", {"title": "ACCEPTED", "owner": "ana"}, world.py)
