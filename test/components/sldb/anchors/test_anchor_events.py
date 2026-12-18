"""An anchor's state change reaches `sldb.api.events` as `sldb.anchor.<state>`.

Each `check_anchors` notes the states; only a change (or a first sight that is not intact)
becomes an event, and a cursor delivers each one once.
"""

from __future__ import annotations

import pytest

import sldb.api as api
from sldb.anchors import check_anchors
from sldb.code.runtime import available
from test_anchors import _edit, world  # noqa: F401

pytestmark = pytest.mark.skipif(not available(), reason="tree-sitter runtime not installed (extra [code])")


def _anchor_events(store, cursor=None):
    answer = api.events(store, desde=cursor)
    return [e for e in answer["events"] if e["source"] == "anchors"], answer["cursor"]


def test_a_change_of_state_is_an_event_once_and_an_unchanged_check_adds_none(world):
    root, store = world
    check_anchors(store)
    found, cursor = _anchor_events(store)
    assert found == []
    _edit(root, "return y", "return y + 1")
    check_anchors(store)
    check_anchors(store)
    found, cursor = _anchor_events(store, cursor)
    assert [(e["type"], e["subject"], e["data"]["from"], e["data"]["to"]) for e in found] == [("sldb.anchor.changed", "m", "intact", "changed")]
    assert _anchor_events(store, cursor)[0] == []
    _edit(root, "def m(", "def moved(")
    check_anchors(store)
    found, _ = _anchor_events(store, cursor)
    assert [(e["type"], e["data"]["from"]) for e in found] == [("sldb.anchor.reconnected", "changed")]


def test_an_old_cursor_without_anchors_still_reads(world):
    import base64
    import json

    root, store = world
    _edit(root, "return y", "return y + 1")
    check_anchors(store)
    old = base64.urlsafe_b64encode(json.dumps({"v": 1, "journal": 0, "git": "", "provenance": []}).encode()).decode()
    assert [e["type"] for e in _anchor_events(store, old)[0]] == ["sldb.anchor.changed"]
