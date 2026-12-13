"""Every code anchor of a store against the code now (code-anchoring.md §4): read-only unless
`record`, which writes the reconnections (new `ref`, a `history` entry) and nothing else.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sldb.api.anchors.anchor_report import AnchorReport
from sldb.api.anchors.reconnect import candidates
from sldb.api.anchors.record_anchor import symbol_of, symbols_of
from sldb.api.anchors.selection_sections import parse_text_ref, sections_of, text_ref
from sldb.models.anchor_state import AnchorState
from sldb.models.code_ref import parse_code_ref
from sldb.code.fingerprints import NORMALIZATION
from sldb.code.runtime import TreeSitterUnavailable

_NODES = ("signature", "docstring", "body")


def check_anchors(store: str | Path | None, pythonpath: str | None = None, record: bool = False) -> list[AnchorReport]:
    """One report per tracked `CodeAnchorDoc`, in store order."""
    from sldb.api.anchors.anchor_docs import anchor_documents, record_reconnection

    reports = []
    for doc in anchor_documents(store, pythonpath):
        report = check_one(doc.root, doc.name, doc.payload)
        if record and report.state is AnchorState.RECONNECTED:
            record_reconnection(store, pythonpath, doc, report.to)
        reports.append(report)
    return reports


def anchor_coverage(store: str | Path | None, pythonpath: str | None = None) -> list[dict[str, Any]]:
    """How many anchors each source file carries, by state: `[{source, total, by_state}]`,
    sorted by source path. The state of every anchor is `check_anchors`'s, read-only."""
    grouped: dict[str, dict[str, Any]] = {}
    for report in check_anchors(store, pythonpath):
        parsed = parse_code_ref(report.ref) or parse_text_ref(report.ref)
        source = parsed[0] if parsed is not None else report.ref
        entry = grouped.setdefault(source, {"source": source, "total": 0, "by_state": {}})
        entry["total"] += 1
        entry["by_state"][report.state.value] = entry["by_state"].get(report.state.value, 0) + 1
    return [grouped[source] for source in sorted(grouped)]


def check_one(root: Path, name: str, payload: dict[str, Any]) -> AnchorReport:
    """The state of one anchor payload against the code under `root`."""
    checked = _checked(payload, name)
    if isinstance(checked, AnchorReport):
        return checked
    ref, parsed, seen = checked
    try:
        return _compare(root, name, ref, parsed, str(payload.get("kind", "")), seen)
    except TreeSitterUnavailable as exc:
        return AnchorReport(name, ref, AnchorState.UNAVAILABLE, detail=str(exc))


def anchor_status(payload: dict[str, Any], source_text: str | bytes, name: str = "") -> AnchorReport:
    """The state of one anchor `payload` against source text the caller already read.

    Nothing is read from disk: the text is scanned in memory and, when the symbol is gone,
    reconnection candidates come only from that same text. `name` is the anchor document's
    name, for the report; the payload itself does not carry it.
    """
    checked = _checked(payload, name)
    if isinstance(checked, AnchorReport):
        return checked
    ref, parsed, seen = checked
    try:
        return _compare_text(name, ref, parsed, str(payload.get("kind", "")), seen, source_text)
    except TreeSitterUnavailable as exc:
        return AnchorReport(name, ref, AnchorState.UNAVAILABLE, detail=str(exc))


def _checked(payload: dict[str, Any], name: str):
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


def _compare_text(name: str, ref: str, parsed: tuple[str, ...], kind: str, seen: dict, source_text: str | bytes) -> AnchorReport:
    if parsed[0] == "text":
        text = source_text.decode("utf-8", errors="replace") if isinstance(source_text, (bytes, bytearray)) else str(source_text)
        return _compare_section(name, ref, parsed[1], parsed[2], kind, seen, text)
    from sldb.code.scan import scan_file

    _, path, qualified = parsed
    src = source_text.encode("utf-8") if isinstance(source_text, str) else bytes(source_text)
    facts = scan_file(path, Path(), src=src)
    if facts and facts[0]["attrs"].get("has_error"):
        return AnchorReport(name, ref, AnchorState.UNPARSEABLE, detail=path)
    found = _symbol_in(facts, qualified)
    if found is not None:
        differs = [node for node in _NODES if found["fingerprints"].get(node) != seen.get(node)]
        return AnchorReport(name, ref, AnchorState.CHANGED, changed=differs) if differs else AnchorReport(name, ref, AnchorState.INTACT)
    return _reconnected_or_lost(name, ref, candidates(None, path, kind, seen, facts))


def _symbol_in(facts: list[dict], name: str) -> dict | None:
    """The fact whose qualified name (with its `~n` suffix, if any) is `name`; the module for an empty name."""
    if not facts:
        return None
    wanted = name or facts[0]["qualified_name"]
    module = facts[0]["id"]
    return next((f for f in facts if (f["id"] if f["kind"] == "module" else f["id"].removeprefix(module + ".")) == wanted or (f["kind"] == "module" and not name)), None)


def _compare(root: Path, name: str, ref: str, parsed: tuple[str, ...], kind: str, seen: dict) -> AnchorReport:
    if parsed[0] == "text":
        _, path, title = parsed
        full = root / path
        if not full.is_file():
            return AnchorReport(name, ref, AnchorState.LOST, detail="no section by that name")
        return _compare_section(name, ref, path, title, kind, seen, full.read_text(encoding="utf-8", errors="replace"))
    _, path, qualified = parsed
    facts = symbols_of(root, path)
    if facts and facts[0]["attrs"].get("has_error"):
        return AnchorReport(name, ref, AnchorState.UNPARSEABLE, detail=path)
    found = symbol_of(root, path, qualified) if facts else None
    if found is not None:
        differs = [node for node in _NODES if found["fingerprints"].get(node) != seen.get(node)]
        return AnchorReport(name, ref, AnchorState.CHANGED, changed=differs) if differs else AnchorReport(name, ref, AnchorState.INTACT)
    return _reconnected_or_lost(name, ref, candidates(root, path, kind, seen, facts))


def _compare_section(name: str, ref: str, path: str, title: str, kind: str, seen: dict, text: str) -> AnchorReport:
    """A text section against its text: intact/changed by the same per-node fingerprints as
    code, and lost (or reconnected, when one other section kept the same body) when its title is gone."""
    sections = sections_of(text)
    found = next((s for s in sections if s["title"] == title), None)
    if found is not None:
        differs = [node for node in _NODES if found["fingerprints"].get(node) != seen.get(node)]
        return AnchorReport(name, ref, AnchorState.CHANGED, changed=differs) if differs else AnchorReport(name, ref, AnchorState.INTACT)
    options = [text_ref(path, s["title"]) for s in sections if s["kind"] == kind and s["fingerprints"].get("body") == seen.get("body")]
    return _reconnected_or_lost(name, ref, options)


def _reconnected_or_lost(name: str, ref: str, options: list[str]) -> AnchorReport:
    if len(options) == 1:
        return AnchorReport(name, ref, AnchorState.RECONNECTED, to=options[0])
    return AnchorReport(name, ref, AnchorState.LOST, candidates=options, detail="no symbol by that name" if not options else "")
