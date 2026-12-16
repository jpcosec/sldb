"""Reading inside one document for the resolver: a value by its path, the sections with their
heading paths and line ranges, and the concrete paths a wildcard value path matches."""

from __future__ import annotations

from fnmatch import fnmatchcase
from pathlib import Path
from typing import Any

from sldb.stores.documents.records.extract import extract_sections
from sldb.stores.store_project_root import store_project_root


def walk_value(value: Any, path: tuple[str, ...]) -> tuple[bool, Any]:
    """`(found, value)` at `path`: a name reaches a key of a dict, a number an item of a list."""
    for segment in path:
        found, value = _step(value, segment)
        if not found:
            return False, None
    return True, value


def _step(value: Any, segment: str) -> tuple[bool, Any]:
    if isinstance(value, dict):
        return (segment in value), value.get(segment)
    if isinstance(value, list) and segment.isdigit() and int(segment) < len(value):
        return True, value[int(segment)]
    return False, None


def expand_paths(value: Any, path: tuple[str, ...]) -> list[tuple[str, ...]]:
    """Every concrete path inside `value` that the (maybe wildcard) `path` matches."""
    if not path:
        return [()]
    keys = _keys(value)
    head, rest = path[0], path[1:]
    matched = [k for k in keys if fnmatchcase(k, head)]
    return [(k, *tail) for k in matched for tail in expand_paths(_step(value, k)[1], rest)]


def _keys(value: Any) -> list[str]:
    if isinstance(value, dict):
        return sorted(str(k) for k in value)
    return [str(i) for i in range(len(value))] if isinstance(value, list) else []


def section_rows(store_path: Path, row: dict[str, str]) -> list[dict[str, Any]]:
    """`{title, heading_path, line_start, line_end}` of every section of the document's file."""
    markdown = (store_project_root(store_path) / row["path"]).read_text(encoding="utf-8")
    return [
        {"title": s.title, "heading_path": s.path, "line_start": s.line_start, "line_end": s.line_end}
        for s in extract_sections(markdown)
    ]
