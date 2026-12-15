"""How one anchor compares against code or text read from disk (code-anchoring.md §4).

`compare_on_disk` reads the anchored file under the project root; the in-memory check
(`anchor_status`) reuses the per-symbol and per-section comparisons here.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sldb.api.anchors.anchor_report import AnchorReport
from sldb.api.anchors.reconnect import candidates
from sldb.api.anchors.record_anchor import symbol_in, symbols_of
from sldb.api.anchors.selection_sections import parse_text_ref, sections_of, text_ref
from sldb.code.fingerprints import NORMALIZATION
from sldb.models.anchor_state import AnchorState
from sldb.models.code_ref import parse_code_ref

_NODES = ("signature", "docstring", "body")


def checked_payload(payload: dict[str, Any], name: str):
    """`(ref, parsed, seen)` of a well-formed payload, or the `AnchorReport` saying why not.

    `parsed` is `("code", path, qualified_name)` or `("text", path, section_title)`."""
    ref, seen = str(payload.get("ref", "")), payload.get("seen")
    code = parse_code_ref(ref)
    text = parse_text_ref(ref) if code is None else None
    if (code is None and text is None) or not isinstance(seen, dict) or "body" not in seen:
        return AnchorReport(name, ref, AnchorState.INVALID, detail="ref form or `seen` block")
    if int(payload.get("normalization", 0) or 0) != NORMALIZATION:
        return AnchorReport(name, ref, AnchorState.RENORMALIZE, detail=f"recorded under normalization {payload.get('normalization')}, current is {NORMALIZATION}")
    return ref, (("code", *code) if code is not None else ("text", *text)), seen


def compare_symbol(name: str, ref: str, found: dict, seen: dict) -> AnchorReport:
    """INTACT when every recorded fingerprint of the symbol still matches, else CHANGED naming the nodes that differ."""
    differs = [node for node in _NODES if found["fingerprints"].get(node) != seen.get(node)]
    return AnchorReport(name, ref, AnchorState.CHANGED, changed=differs) if differs else AnchorReport(name, ref, AnchorState.INTACT)


def compare_on_disk(root: Path, name: str, ref: str, parsed: tuple[str, ...], kind: str, seen: dict) -> AnchorReport:
    if parsed[0] == "text":
        return _compare_text_file(root, name, ref, parsed, kind, seen)
    _, path, qualified = parsed
    facts = symbols_of(root, path)
    if facts and facts[0]["attrs"].get("has_error"):
        return AnchorReport(name, ref, AnchorState.UNPARSEABLE, detail=path)
    found = symbol_in(facts, qualified)
    if found is not None:
        return compare_symbol(name, ref, found, seen)
    return reconnected_or_lost(name, ref, candidates(root, path, kind, seen, facts))


def _compare_text_file(root: Path, name: str, ref: str, parsed: tuple[str, ...], kind: str, seen: dict) -> AnchorReport:
    """A text anchor against its file on disk; LOST when the file is gone."""
    _, path, title = parsed
    full = root / path
    if not full.is_file():
        return AnchorReport(name, ref, AnchorState.LOST, detail="no section by that name")
    return compare_section(name, ref, path, title, kind, seen, full.read_text(encoding="utf-8", errors="replace"))


def compare_section(name: str, ref: str, path: str, title: str, kind: str, seen: dict, text: str, sections: list[dict] | None = None) -> AnchorReport:
    """A text section against its text: intact/changed by the same per-node fingerprints as
    code, and lost (or reconnected, when one other section kept the same body) when its title is gone."""
    sections = sections_of(text) if sections is None else sections
    found = next((s for s in sections if s["title"] == title), None)
    if found is not None:
        differs = [node for node in _NODES if found["fingerprints"].get(node) != seen.get(node)]
        return AnchorReport(name, ref, AnchorState.CHANGED, changed=differs) if differs else AnchorReport(name, ref, AnchorState.INTACT)
    options = [text_ref(path, s["title"]) for s in sections if s["kind"] == kind and s["fingerprints"].get("body") == seen.get("body")]
    return reconnected_or_lost(name, ref, options)


def reconnected_or_lost(name: str, ref: str, options: list[str]) -> AnchorReport:
    if len(options) == 1:
        return AnchorReport(name, ref, AnchorState.RECONNECTED, to=options[0])
    return AnchorReport(name, ref, AnchorState.LOST, candidates=options, detail="no symbol by that name" if not options else "")
