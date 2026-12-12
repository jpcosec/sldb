"""Every code anchor of a store against the code now (code-anchoring.md §4): read-only unless
`record`, which writes the reconnections (new `ref`, a `history` entry) and nothing else.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sldb.api.anchors.anchor_report import AnchorReport
from sldb.api.anchors.reconnect import candidates
from sldb.api.anchors.record_anchor import symbol_of, symbols_of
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
        parsed = parse_code_ref(report.ref)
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
    """`(ref, parsed, seen)` of a well-formed payload, or the `AnchorReport` saying why not."""
    ref, seen = str(payload.get("ref", "")), payload.get("seen")
    parsed = parse_code_ref(ref)
    if parsed is None or not isinstance(seen, dict) or "body" not in seen:
        return AnchorReport(name, ref, AnchorState.INVALID, detail="ref form or `seen` block")
    if int(payload.get("normalization", 0) or 0) != NORMALIZATION:
        return AnchorReport(name, ref, AnchorState.RENORMALIZE, detail=f"recorded under normalization {payload.get('normalization')}, current is {NORMALIZATION}")
    return ref, parsed, seen


def _compare_text(name: str, ref: str, parsed: tuple[str, str], kind: str, seen: dict, source_text: str | bytes) -> AnchorReport:
    from sldb.code.scan import scan_file

    path, qualified = parsed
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


def _compare(root: Path, name: str, ref: str, parsed: tuple[str, str], kind: str, seen: dict) -> AnchorReport:
    path, qualified = parsed
    facts = symbols_of(root, path)
    if facts and facts[0]["attrs"].get("has_error"):
        return AnchorReport(name, ref, AnchorState.UNPARSEABLE, detail=path)
    found = symbol_of(root, path, qualified) if facts else None
    if found is not None:
        differs = [node for node in _NODES if found["fingerprints"].get(node) != seen.get(node)]
        return AnchorReport(name, ref, AnchorState.CHANGED, changed=differs) if differs else AnchorReport(name, ref, AnchorState.INTACT)
    return _reconnected_or_lost(name, ref, candidates(root, path, kind, seen, facts))


def _reconnected_or_lost(name: str, ref: str, options: list[str]) -> AnchorReport:
    if len(options) == 1:
        return AnchorReport(name, ref, AnchorState.RECONNECTED, to=options[0])
    return AnchorReport(name, ref, AnchorState.LOST, candidates=options, detail="no symbol by that name" if not options else "")
