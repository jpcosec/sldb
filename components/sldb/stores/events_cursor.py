"""Opaque composite cursor of the write-event stream (`events` in `events.py`)."""

from __future__ import annotations

import base64
import json
from typing import Any

from sldb.stores.events_writes import _write_id
from sldb.core.exceptions import SLDBValidationError


def _next(cursor: dict[str, Any], writes: list[dict[str, Any]], orders: dict[str, int], head: str) -> dict[str, Any]:
    """The cursor after this call: journal and git advanced, provenance ids accumulated."""
    return {"v": 1, "journal": max([cursor["journal"], *orders.values()]),
            "git": head or cursor["git"],
            "provenance": sorted(set(cursor["provenance"]) | {_write_id(w) for w in writes if w["source"] == "provenance"})}


def _encode(cursor: dict[str, Any]) -> str:
    """The opaque composite cursor: base64url of its JSON form."""
    raw = json.dumps(cursor, sort_keys=True, separators=(",", ":")).encode()
    return base64.urlsafe_b64encode(raw).decode()


def _decode(desde: str | None) -> dict[str, Any]:
    """The cursor `desde` names; no cursor is the beginning of every source, and a
    malformed one is refused instead of silently replaying or skipping history."""
    if desde is None:
        return {"v": 1, "journal": 0, "git": "", "provenance": [], "anchors": 0}
    try:
        cursor = json.loads(base64.urlsafe_b64decode(desde.encode()))
        return {"v": 1, "journal": int(cursor["journal"]), "git": str(cursor["git"]),
                "provenance": [str(p) for p in cursor["provenance"]], "anchors": int(cursor.get("anchors", 0))}
    except Exception as exc:
        raise SLDBValidationError(f"invalid events cursor: {desde!r}") from exc
