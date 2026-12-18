"""Anchor state changes, as the write-event stream reads them (`sldb.anchor.<state>`).

Each `check_anchors` compares every anchor's state with the one the previous check left in
`<cache>/anchor_states.json` and appends one line per change to `<cache>/anchor_events.jsonl`:
`{seq, time, anchor, ref, from, to}`. An anchor seen for the first time counts as a change
only when it is not `intact`. Both files live in the cache on purpose, like the MCP's
signal log: watching anchors writes no tracked document.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from sldb.store.layout import cache_dir

STATES = "anchor_states.json"
EVENTS = "anchor_events.jsonl"


def note_states(store_path: Path, reports: list[Any]) -> list[dict[str, Any]]:
    """Record the states of `reports`; return the change lines appended."""
    directory = cache_dir(store_path)
    directory.mkdir(parents=True, exist_ok=True)
    previous = _read_states(directory / STATES)
    changes = [_change(r, previous.get(r.document)) for r in reports if _changed(r, previous.get(r.document))]
    _append(directory / EVENTS, changes, len(anchor_events(store_path)))
    (directory / STATES).write_text(json.dumps({**previous, **{r.document: r.state.value for r in reports}}, sort_keys=True), encoding="utf-8")
    return changes


def anchor_events(store_path: Path) -> list[dict[str, Any]]:
    """Every change line, oldest first."""
    path = cache_dir(store_path) / EVENTS
    if not path.is_file():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def _changed(report: Any, before: str | None) -> bool:
    return report.state.value != before if before is not None else report.state.value != "intact"


def _change(report: Any, before: str | None) -> dict[str, Any]:
    return {"anchor": report.document, "ref": report.ref, "from": before, "to": report.state.value}


def _append(path: Path, changes: list[dict[str, Any]], seq: int) -> None:
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    with path.open("a", encoding="utf-8") as out:
        for offset, change in enumerate(changes, start=1):
            change.update(seq=seq + offset, time=now)
            out.write(json.dumps(change, sort_keys=True) + "\n")


def _read_states(path: Path) -> dict[str, str]:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
