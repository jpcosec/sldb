"""Anchor state changes of the write-event stream (`events` in `events.py`), from `anchor_state_log`."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sldb.store.anchor_state_log import anchor_events


def _anchor_events(store_path: Path, after: int) -> tuple[list[dict[str, Any]], int]:
    """`(envelopes of the changes after seq `after`, the last seq)`."""
    changes = anchor_events(store_path)
    found = [_envelope(change) for change in changes if change["seq"] > after]
    return found, max([after, *(change["seq"] for change in changes)])


def _envelope(change: dict[str, Any]) -> dict[str, Any]:
    """One anchor state change as a CloudEvents-shaped event."""
    return {"id": f"anchors:{change['seq']}", "source": "anchors", "type": f"sldb.anchor.{change['to']}",
            "time": change["time"], "subject": change["anchor"], "data": change}
