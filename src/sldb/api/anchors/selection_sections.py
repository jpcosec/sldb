"""Markdown/text sections for selection resolution: ATX headings outside fenced code."""

from __future__ import annotations

import hashlib
import re
from typing import Any

from sldb.api.anchors.selection_text import line_texts, span_of
from sldb.models.code_ref import SUFFIXES

_HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")


def resolve_text_selection(path: str, text: str, selection: dict[str, Any]) -> dict[str, Any]:
    """The innermost section containing the selection, with its ancestor chain as containers."""
    sections = _sections(line_texts(text))
    node = max((s for s in sections if s["start_line"] <= selection["start_line"] <= s["end_line"]), key=lambda s: s["start_line"])
    return {"ref": f"{path}#{node['title']}", "kind": node["kind"], "type": node["kind"], "name": node["title"] or None,
            "level": node["level"], "span": span_of(text, node["start_line"], node["end_line"]), "containers": _chain(path, text, sections, node)}


def parse_text_ref(ref: str) -> tuple[str, str] | None:
    """`(path, title)` of a `<path>#<section>` text reference, or None when `ref` does not have the form.

    An empty title names the document before the first heading. Code-suffixed paths are not text
    references: a code symbol is named by its `code:` ref, never by a `#` fragment.
    """
    if not isinstance(ref, str) or ref.startswith("code:") or "#" not in ref:
        return None
    path, _, title = ref.partition("#")
    if not path or path.startswith("/") or ".." in path.split("/") or path.endswith(SUFFIXES):
        return None
    return path, title.strip()


def text_ref(path: str, title: str) -> str:
    return f"{path}#{title}"


def sections_of(text: str) -> list[dict[str, Any]]:
    """Every section (or the heading-less document) of `text`, each with the fingerprints an
    anchor keeps of it: `signature` is the heading line, `shape` is it without the title (the
    heading marks alone), `docstring` is None and `body` is the section's own lines — up to the
    next heading of any level, so a subsection never moves its parent's body."""
    lines = line_texts(text)
    raw = _sections(lines)
    return [{**section, "fingerprints": _fingerprints(lines, raw, i)} for i, section in enumerate(raw)]


def find_section(text: str, title: str) -> dict[str, Any] | None:
    """The first section of `text` titled `title` (with fingerprints), or None."""
    return next((s for s in sections_of(text) if s["title"] == title), None)


def _fingerprints(lines: list[str], raw: list[dict[str, Any]], i: int) -> dict[str, Any]:
    section = raw[i]
    direct_end = raw[i + 1]["start_line"] - 1 if i + 1 < len(raw) else section["end_line"]
    body_start = section["start_line"] + 1 if section["level"] else section["start_line"]
    body = _trimmed([line.rstrip() for line in lines[body_start - 1:direct_end]])
    signature = " ".join(lines[section["start_line"] - 1].split()) if section["level"] else "document"
    shape = "#" * section["level"] if section["level"] else "document"
    return {"signature": _sha(signature), "shape": _sha(shape), "docstring": None, "body": _sha("\n".join(body))}


def _trimmed(body: list[str]) -> list[str]:
    """The section's body lines without the blank lines at either end."""
    while body and not body[0]:
        body.pop(0)
    while body and not body[-1]:
        body.pop()
    return body


def _sha(value: str) -> str:
    return "sha256:" + hashlib.sha256(value.encode("utf-8")).hexdigest()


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
