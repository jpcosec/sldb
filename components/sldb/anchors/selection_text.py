"""Selection arithmetic over a text: character offsets and 1-based lines / 0-based columns.

A selection is ``{start_offset, end_offset}`` (character offsets, end exclusive) or
``{start_line, end_line, start_column?, end_column?}`` (lines 1-based, columns 0-based;
a missing column covers the whole line). ``normalize`` resolves either form to both
forms plus the exact quote, and raises ValueError naming what is wrong.
"""

from __future__ import annotations

import bisect
from typing import Any

_FIELDS = ("start_offset", "end_offset", "start_line", "end_line", "start_column", "end_column")


def line_starts(text: str) -> list[int]:
    return [0] + [i + 1 for i, ch in enumerate(text) if ch == "\n"]


def line_texts(text: str) -> list[str]:
    return text.splitlines() or [""]


def offset_at(text: str, line: int, column: int) -> int:
    lines, starts = line_texts(text), line_starts(text)
    if not 1 <= line <= len(lines) or not 0 <= column <= len(lines[line - 1]):
        raise ValueError(f"line/column outside the text: {line}:{column}")
    return starts[line - 1] + column


def at_offset(text: str, offset: int) -> tuple[int, int]:
    if not 0 <= offset <= len(text):
        raise ValueError(f"offset outside the text: {offset}")
    line = bisect.bisect_right(line_starts(text), offset)
    return line, offset - line_starts(text)[line - 1]


def normalize(text: str, selection: dict[str, Any]) -> dict[str, Any]:
    """The selection in both forms, with its exact quote; ValueError when invalid."""
    given = {k: _int(selection, k) for k in _FIELDS if selection.get(k) is not None}
    start, end = _ends(text, given)
    start_line, start_column = at_offset(text, start)
    end_line, end_column = at_offset(text, end)
    return {"start_offset": start, "end_offset": end, "start_line": start_line, "start_column": start_column,
            "end_line": end_line, "end_column": end_column, "quote": text[start:end]}


def _int(selection: dict[str, Any], key: str) -> int:
    value = selection[key]
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"selection {key} must be an integer: {value!r}")
    return value


def _ends(text: str, given: dict[str, int]) -> tuple[int, int]:
    if "start_offset" in given:
        start, end = given["start_offset"], given.get("end_offset", given["start_offset"])
    elif "start_line" in given:
        start, end = _line_ends(text, given)
    else:
        raise ValueError("selection needs start_offset or start_line")
    if not 0 <= start <= end <= len(text):
        raise ValueError(f"selection outside the text or reversed: {start}..{end}")
    return start, end


def _line_ends(text: str, given: dict[str, int]) -> tuple[int, int]:
    lines = line_texts(text)
    end_line = given.get("end_line", given["start_line"])
    start = offset_at(text, given["start_line"], given.get("start_column", 0))
    end = offset_at(text, end_line, given.get("end_column", _end_column(lines, given, end_line)))
    return start, end


def _end_column(lines: list[str], given: dict[str, int], end_line: int) -> int:
    return len(lines[end_line - 1]) if 1 <= end_line <= len(lines) else -1


def span_of(text: str, start_line: int, end_line: int) -> dict[str, Any]:
    """A whole-line span (code facts carry lines only): offsets cover those lines."""
    return {"start_line": start_line, "end_line": end_line, "start_offset": offset_at(text, start_line, 0),
            "end_offset": offset_at(text, end_line, len(line_texts(text)[end_line - 1])),
            "start_column": 0, "end_column": len(line_texts(text)[end_line - 1])}


def annotation(path: str, selection: dict[str, Any], text: str) -> dict[str, Any]:
    """W3C Web Annotation on `path`: TextQuoteSelector (cita exacta) + FragmentSelector RFC 5147."""
    exact, start = selection["quote"], selection["start_offset"]
    quote = {"type": "TextQuoteSelector", "exact": exact, "prefix": text[max(0, start - 32):start], "suffix": text[selection["end_offset"]:selection["end_offset"] + 32]}
    fragment = {"type": "FragmentSelector", "conformsTo": "http://data.canonicalization.org/rfc5147.xml#fragid",
                "value": f"line={selection['start_line']},{selection['end_line']}"} 
    return {"@context": "http://www.w3.org/ns/anno.jsonld", "type": "Annotation",
            "target": {"type": "SpecificResource", "source": path, "selector": [quote, fragment]}}
