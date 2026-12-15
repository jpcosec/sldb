"""Journal/provenance events of the write-event stream (`events` in `events.py`)."""

from __future__ import annotations

from typing import Any


def _write_events(writes: list[dict[str, Any]], orders: dict[str, int], cursor: dict[str, Any]) -> list[dict[str, Any]]:
    """Journal/provenance envelopes of `recent_writes` not yet delivered by the cursor."""
    seen = set(cursor["provenance"])
    found = []
    for write in writes:
        ident = _write_id(write)
        if write["source"] == "write_journal":
            if orders.get(write["batch_id"], 0) > cursor["journal"]:
                found.append(_envelope(write, ident))
        elif ident not in seen:
            found.append(_envelope(write, ident))
    return found


def _write_id(write: dict[str, Any]) -> str:
    """Stable id of a `recent_writes` entry, across calls."""
    if write["source"] == "write_journal":
        return f"write_journal:{write['batch_id']}:{write['model']}:{write['name']}:{write['action']}"
    return f"provenance:{write['model']}:{write['name']}:{write['at']}:{write['after_hash']}"


def _envelope(write: dict[str, Any], ident: str) -> dict[str, Any]:
    """One `recent_writes` entry as a CloudEvents-shaped event."""
    action = write["action"] or "write"
    return {"id": ident, "source": write["source"], "type": f"sldb.document.{action}",
            "time": write["at"], "subject": f"{write['model']}:{write['name']}", "data": write}
