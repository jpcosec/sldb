"""`anchors check` grouped by source file: one parse per file, freed with its group."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sldb.api.anchors.anchor_comparison import checked_payload, compare_section, compare_symbol, reconnected_or_lost
from sldb.api.anchors.anchor_docs import record_reconnection
from sldb.api.anchors.anchor_groups import AnchorLight, plan_groups
from sldb.api.anchors.anchor_report import AnchorReport
from sldb.api.anchors.anchor_stream import anchor_at
from sldb.api.anchors.record_anchor import symbol_in, symbols_of
from sldb.api.anchors.reconnect import matches, project_compact_facts, ref_of, same_file_candidates
from sldb.api.anchors.selection_sections import sections_of
from sldb.code.runtime import TreeSitterUnavailable
from sldb.models.anchor_state import AnchorState


class GroupChecker:
    def __init__(self, store: Any, pythonpath: str | None, record: bool, planned: tuple):
        self.store, self.pythonpath, self.record = store, pythonpath, record
        self.store_path, self.cls, self.by_path, self.project = planned[0], planned[1], planned[2], {}

    def run(self, groups: dict, order: list[str]) -> list[AnchorReport]:
        reports: dict[str, AnchorReport] = {}
        for key, lights in groups.items():
            reports.update(self._group(key, lights))
        return [reports[name] for name in order]

    def _group(self, key: tuple[str, ...], lights: list[AnchorLight]) -> dict[str, AnchorReport]:
        if key[0] == "code":
            return self._code(key, lights)
        if key[0] == "text":
            return self._text(key, lights)
        return {light.name: self._one(light) for light in lights}

    def _one(self, light: AnchorLight) -> AnchorReport:
        doc = self._doc(light)
        if doc is None:
            return AnchorReport(light.name, "", AnchorState.LOST, detail="document gone")
        checked = checked_payload(doc.payload, light.name)
        report = checked if isinstance(checked, AnchorReport) else AnchorReport(light.name, checked[0], AnchorState.LOST, detail="no source group")
        return self._finish(doc, report)

    def _doc(self, light: AnchorLight) -> Any:
        return anchor_at(self.store_path, self.cls, self.by_path[light.path], light.path)

    def _finish(self, doc: Any, report: AnchorReport) -> AnchorReport:
        if self.record and report.state is AnchorState.RECONNECTED:
            record_reconnection(self.store, self.pythonpath, doc, report.to)
        return report

    def _code(self, key: tuple[str, ...], lights: list[AnchorLight]) -> dict[str, AnchorReport]:
        root, path = Path(key[1]), key[2]
        try: facts, unavailable = symbols_of(root, path), None
        except TreeSitterUnavailable as exc: facts, unavailable = None, exc
        return {light.name: self._code_one(root, path, facts, unavailable, light) for light in lights}

    def _code_one(self, root: Path, path: str, facts: Any, unavailable: Any, light: AnchorLight) -> AnchorReport:
        doc = self._doc(light)
        if doc is None:
            return AnchorReport(light.name, "", AnchorState.LOST, detail="document gone")
        checked = checked_payload(doc.payload, light.name)
        if isinstance(checked, AnchorReport) or unavailable is not None:
            report = checked if isinstance(checked, AnchorReport) else AnchorReport(light.name, checked[0], AnchorState.UNAVAILABLE, detail=str(unavailable))
            return report
        ref, parsed, seen = checked
        return self._finish(doc, self._against(root, path, facts, light.name, ref, parsed, doc, seen))

    def _against(self, root: Path, path: str, facts: Any, name: str, ref: str, parsed: tuple, doc: Any, seen: dict) -> AnchorReport:
        if facts and facts[0]["attrs"].get("has_error"):
            return AnchorReport(name, ref, AnchorState.UNPARSEABLE, detail=path)
        found = symbol_in(facts, parsed[2])
        if found is not None:
            return compare_symbol(name, ref, found, seen)
        return reconnected_or_lost(name, ref, self._lost(root, path, str(doc.payload.get("kind", "")), seen, facts))

    def _lost(self, root: Path, path: str, kind: str, seen: dict, facts: Any) -> list[str]:
        here = same_file_candidates(facts or [], kind, seen)
        return here or [ref_of(f) for f in self._project(root) if f["path"] != path and matches(f, kind, seen)]

    def _project(self, root: Path) -> list[dict[str, Any]]:
        return self.project[str(root)] if str(root) in self.project else self.project.setdefault(str(root), project_compact_facts(root))

    def _text(self, key: tuple[str, ...], lights: list[AnchorLight]) -> dict[str, AnchorReport]:
        root, path, full = Path(key[1]), key[2], Path(key[1]) / key[2]
        text = full.read_text(encoding="utf-8", errors="replace") if full.is_file() else None
        sections = sections_of(text) if text is not None else None
        return {light.name: self._text_one(root, path, text, sections, light) for light in lights}

    def _text_one(self, root: Path, path: str, text: Any, sections: Any, light: AnchorLight) -> AnchorReport:
        doc = self._doc(light)
        if doc is None:
            return AnchorReport(light.name, "", AnchorState.LOST, detail="document gone")
        checked = checked_payload(doc.payload, light.name)
        if isinstance(checked, AnchorReport):
            return checked
        ref, parsed, seen = checked
        report = _text_report(light.name, ref, path, parsed, doc, seen, text, sections)
        return self._finish(doc, report)


def check_grouped(store: str | Path | None, pythonpath: str | None = None, record: bool = False) -> list[AnchorReport]:
    """One report per tracked `CodeAnchorDoc`, in store order (see the module docstring)."""
    planned = plan_groups(store, pythonpath)
    return GroupChecker(store, pythonpath, record, planned).run(planned[3], planned[4])



def _text_report(name: str, ref: str, path: str, parsed: tuple, doc: Any, seen: dict, text: Any, sections: Any) -> AnchorReport:
    if text is None:
        return AnchorReport(name, ref, AnchorState.LOST, detail="no section by that name")
    return compare_section(name, ref, path, parsed[2], str(doc.payload.get("kind", "")), seen, text, sections)
