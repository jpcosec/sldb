"""The store's write-event stream, derived from the evidence the store already keeps.

`events(store, desde=<cursor>)` (docs/architecture/write-event-stream.md, phase 1) merges,
oldest first, the write journal and provenance stamps (via `recent_writes`, in
`events_writes`) and the git range `cursor..HEAD` (in `events_git`), dropping a git event
the journal or a stamp already reported for the same document at the same time. Each event
is a CloudEvents-shaped envelope `{id, source, type, time, subject, data}`; the returned
`cursor` is opaque and composite (`events_cursor`), so polling again from it repeats
nothing. With no cursor, journal and provenance are replayed from the start and the git
range is empty: there is no previous HEAD to range from until a first call fixes one.
Nothing here writes to the store or serves; it is a read to poll. Phase 2
(`events_subscription`) filters the derived stream by a declared
`SubscriptionDoc` when `suscripcion` is given, without moving the cursor.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sldb.stores.events_anchors import _anchor_events
from sldb.stores.events_cursor import _decode, _encode, _next
from sldb.stores.events_git import _git_events, _resolve
from sldb.stores.events_subscription import _subscribed
from sldb.stores.events_writes import _write_events
from sldb.stores.open_store import open_store
from sldb.stores.recent_writes import recent_writes
from sldb.store import write_journal

_PRIORITY = {"write_journal": 0, "provenance": 1, "git": 2, "anchors": 3}


def events(store: str | Path | None, desde: str | None = None, hasta: str | None = None,
           suscripcion: Any = None) -> dict[str, Any]:
    """Events since `desde` (an opaque cursor from a previous call; None starts at the
    beginning of the journal/provenance evidence and fixes git's HEAD), oldest first, as
    `{events, cursor}`. `hasta` bounds the git range (default `HEAD`); the journal and
    provenance evidence is not time-bounded by it. `suscripcion` (a `SubscriptionDoc`,
    a mapping with its fields, or the name of one declared in the store) keeps only
    the events it takes; the cursor still advances past the rest.
    """
    cursor = _decode(desde)
    location = open_store(store, mode="readonly")
    writes = recent_writes(store)
    orders = {e["batch_id"]: e["order"] for e in write_journal.entries(location.store_path)}
    head = _resolve(location.project_root, hasta or "HEAD")
    anchored, last_anchor = _anchor_events(location.store_path, cursor["anchors"])
    found = _write_events(list(reversed(writes)), orders, cursor) + (_git_events(location, cursor["git"], head, writes) if cursor["git"] and head else []) + anchored
    found.sort(key=lambda e: (e["time"] or "", _PRIORITY[e["source"]]))  # stable: keeps each source's order
    found = _subscribed(found, suscripcion, location.store_path)
    return {"events": found, "cursor": _encode({**_next(cursor, writes, orders, head), "anchors": last_anchor})}
