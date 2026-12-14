"""The state of one anchor against source text the caller already read (`anchor_status`).

Nothing is read from disk: the text is scanned in memory, and reconnection candidates come
only from that same text.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sldb.api.anchors.anchor_comparison import checked_payload, compare_section, compare_symbol, reconnected_or_lost
from sldb.api.anchors.anchor_report import AnchorReport
from sldb.api.anchors.reconnect import candidates
from sldb.code.runtime import TreeSitterUnavailable
from sldb.models.anchor_state import AnchorState


def anchor_status(payload: dict[str, Any], source_text: str | bytes, name: str = "") -> AnchorReport:
    """The state of one anchor `payload` against source text the caller already read.

    Nothing is read from disk: the text is scanned in memory and, when the symbol is gone,
    reconnection candidates come only from that same text. `name` is the anchor document's
    name, for the report; the payload itself does not carry it.
    """
    checked = checked_payload(payload, name)
    if isinstance(checked, AnchorReport):
        return checked
    ref, parsed, seen = checked
    try:
        return compare_in_memory(name, ref, parsed, str(payload.get("kind", "")), seen, source_text)
    except TreeSitterUnavailable as exc:
        return AnchorReport(name, ref, AnchorState.UNAVAILABLE, detail=str(exc))


def compare_in_memory(name: str, ref: str, parsed: tuple[str, ...], kind: str, seen: dict, source_text: str | bytes) -> AnchorReport:
    if parsed[0] == "text":
        return compare_section(name, ref, parsed[1], parsed[2], kind, seen, _as_text(source_text))
    _, path, qualified = parsed
    facts = _code_facts(path, source_text)
    if facts and facts[0]["attrs"].get("has_error"):
        return AnchorReport(name, ref, AnchorState.UNPARSEABLE, detail=path)
    found = _symbol_in(facts, qualified)
    if found is not None:
        return compare_symbol(name, ref, found, seen)
    return reconnected_or_lost(name, ref, candidates(None, path, kind, seen, facts))


def _as_text(source_text: str | bytes) -> str:
    return source_text.decode("utf-8", errors="replace") if isinstance(source_text, (bytes, bytearray)) else str(source_text)


def _code_facts(path: str, source_text: str | bytes) -> list[dict]:
    """The code facts of `path`, scanned from the source the caller already read."""
    from sldb.code.scan import scan_file

    src = source_text.encode("utf-8") if isinstance(source_text, str) else bytes(source_text)
    return scan_file(path, Path(), src=src)


def _symbol_in(facts: list[dict], name: str) -> dict | None:
    """The fact whose qualified name (with its `~n` suffix, if any) is `name`; the module for an empty name."""
    if not facts:
        return None
    wanted = name or facts[0]["qualified_name"]
    module = facts[0]["id"]
    return next((f for f in facts if (f["id"] if f["kind"] == "module" else f["id"].removeprefix(module + ".")) == wanted or (f["kind"] == "module" and not name)), None)
