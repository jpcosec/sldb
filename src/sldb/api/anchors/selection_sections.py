"""Markdown/text sections for selection resolution: ATX headings outside fenced code."""

from __future__ import annotations

import re
from typing import Any

from sldb.api.anchors.selection_text import line_texts, span_of

_HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")


def resolve_text_selection(path: str, text: str, selection: dict[str, Any]) -> dict[str, Any]:
    """The innermost section containing the selection, with its ancestor chain as containers."""
    sections = _sections(line_texts(text))
    node = max((s for s in sections if s["start_line"] <= selection["start_line"] <= s["end_line"]), key=lambda s: s["start_line"])
    return {"ref": f"{path}#{node['title']}", "kind": node["kind"], "type": node["kind"], "name": node["title"] or None,
            "level": node["level"], "span": span_of(text, node["start_line"], node["end_line"]), "containers": _chain(path, text, sections, node)}


def _chain(path: str, text: str, sections: list[dict[str, Any]], node: dict[str, Any]) -> list[dict[str, Any]]:
    chain = [s for s in sections if s is not node and s["level"] < node["level"] and s["start_line"] <= node["start_line"] <= s["end_line"]]
    return [{"ref": f"{path}#{s['title']}", "kind": s["kind"], "type": s["kind"], "name": s["title"] or None, "level": s["level"],
             "span": span_of(text, s["start_line"], s["end_line"])} for s in chain]


def _sections(lines: list[str]) -> list[dict[str, Any]]:
    heads = _headings(lines)
    raw = [{"level": 0, "title": "", "kind": "document", "start_line": 1}] + heads if heads and heads[0]["start_line"] > 1 else heads
    return [{**s, "end_line": _end(raw, i, len(lines))} for i, s in enumerate(raw)] or [{"level": 0, "title": "", "kind": "document", "start_line": 1, "end_line": len(lines)}]


def _end(raw: list[dict[str, Any]], i: int, last: int) -> int:
    for nxt in raw[i + 1:]:
        if nxt["level"] <= raw[i]["level"]:
            return nxt["start_line"] - 1
    return last


def _headings(lines: list[str]) -> list[dict[str, Any]]:
    found, fence = [], None
    for number, line in enumerate(lines, 1):
        fence = _fence(line, fence)
        match = None if fence else _HEADING.match(line)
        if match:
            found.append({"level": len(match.group(1)), "title": match.group(2).strip(), "kind": "section", "start_line": number})
    return found


def _fence(line: str, fence: str | None) -> str | None:
    stripped = line.lstrip()
    if fence is None and stripped.startswith(("```", "~~~")):
        return stripped[:3]
    return None if fence and stripped.startswith(fence) else fence
