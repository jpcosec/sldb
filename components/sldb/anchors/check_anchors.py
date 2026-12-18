"""Every code anchor of a store against the code now (code-anchoring.md §4): read-only unless
`record`, which writes the reconnections (new `ref`, a `history` entry) and nothing else.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sldb.anchors.anchor_comparison import checked_payload, compare_on_disk
from sldb.anchors.anchor_report import AnchorReport
from sldb.anchors.selection_sections import parse_text_ref
from sldb.models.anchor_state import AnchorState
from sldb.models.code_ref import parse_code_ref
from sldb.code.runtime import TreeSitterUnavailable



def check_anchors(store: str | Path | None, pythonpath: str | None = None, record: bool = False) -> list[AnchorReport]:
    """One report per tracked `CodeAnchorDoc`, in store order, grouped by source file so each
    file is parsed once and freed with its group (anchor_group_check). A state that changed
    since the previous check is noted for `sldb.api.events` (`anchor_state_log`)."""
    from sldb.anchors.anchor_group_check import check_grouped
    from sldb.store.anchor_state_log import note_states
    from sldb.stores.open_store import open_store

    reports = check_grouped(store, pythonpath, record)
    note_states(open_store(store, mode="readonly").store_path, reports)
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
    checked = checked_payload(payload, name)
    if isinstance(checked, AnchorReport):
        return checked
    ref, parsed, seen = checked
    try:
        return compare_on_disk(root, name, ref, parsed, str(payload.get("kind", "")), seen)
    except TreeSitterUnavailable as exc:
        return AnchorReport(name, ref, AnchorState.UNAVAILABLE, detail=str(exc))
