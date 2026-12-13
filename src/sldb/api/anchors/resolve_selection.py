"""Resolve a selection (file and range) to the innermost node containing it, and anchor from it.

Code (`.py`, `.ts`, `.tsx`, `.js`, `.jsx`, `.sql`) resolves over the tree-sitter facts
`sldb.code.scan` already produces: the innermost definition containing the selection,
its `code:<path>::<qualified_name>` ref, its kind and the chain of containers. Markdown
and text resolve to the innermost ATX heading section (or the document before the first
heading). The result carries the exact quote and a W3C Web Annotation (`SpecificResource`
with TextQuoteSelector and FragmentSelector RFC 5147). Code spans are line-granular,
because the facts carry lines only.

`record_anchor_from_selection` anchors on that node instead of on a ref: the block
`record_anchor` returns, plus `selection` and `annotation`, ready for `write_anchor`.
Re-recording after an edit (resolving again and writing the same anchor) refreshes the
fingerprints and the quote on the resulting node.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sldb.api.anchors.record_anchor import record_anchor
from sldb.api.anchors.selection_sections import resolve_text_selection
from sldb.api.anchors.selection_text import annotation, normalize, span_of
from sldb.models.code_ref import SUFFIXES, code_ref, parse_code_ref

_UNANCHORED = {"assignment", "call", "column", "constraint"}


def resolve_selection(root: Path, path: str, selection: dict[str, Any] | None = None, **kw: Any) -> dict[str, Any]:
    """`{ref, kind, type, name, path, span, selection, quote, containers, annotation}` for `selection` in `path` under `root`."""
    text, normalized = _text_and_selection(root, path, {**(selection or {}), **kw})
    resolved = _code(root, path, text, normalized) if path.endswith(SUFFIXES) else resolve_text_selection(path, text, normalized)
    return {**resolved, "path": path, "selection": normalized, "quote": normalized["quote"],
            "annotation": annotation(path, normalized, text)}


def record_anchor_from_selection(root: Path, path: str, selection: dict[str, Any] | None = None, **kw: Any) -> dict[str, Any]:
    """The `record_anchor` block of the node `selection` resolves to, with the quote kept.

    Raises:
        ValueError: The selection is invalid or does not resolve to a code symbol.
    """
    resolved = resolve_selection(root, path, selection, **kw)
    if parse_code_ref(resolved["ref"]) is None:
        raise ValueError(f"selection resolves to {resolved['ref']!r} in {path}, not a code symbol")
    block = record_anchor(root, resolved["ref"])
    return {**block, "selection": resolved["selection"], "annotation": resolved["annotation"]}


def _text_and_selection(root: Path, path: str, selection: dict[str, Any]) -> tuple[str, dict[str, Any]]:
    full = _file(root, path)
    text = full.read_text(encoding="utf-8", errors="replace")
    return text, normalize(text, selection)


def _file(root: Path, path: str) -> Path:
    parts = Path(path).parts
    if not path or Path(path).is_absolute() or ".." in parts:
        raise ValueError(f"selection path outside the project root: {path!r}")
    full = root / path
    if not full.resolve().is_relative_to(root.resolve()):
        raise ValueError(f"selection path outside the project root: {path!r}")
    if not full.is_file():
        raise FileNotFoundError(f"selection file not found: {path}")
    return full


def _code(root: Path, path: str, text: str, selection: dict[str, Any]) -> dict[str, Any]:
    from sldb.code.scan import scan_file

    facts = [f for f in scan_file(path, root) if f["kind"] not in _UNANCHORED and f.get("qualified_name") is not None]
    containing = [f for f in facts if _contains(f, selection)]
    if not containing:
        raise ValueError(f"no code node in {path} contains the selection")
    node = min(containing, key=lambda f: _size(f, selection))
    return {"ref": _ref(path, node), "kind": node["kind"], "name": node.get("name"), "qualified_name": node.get("qualified_name"),
            "span": span_of(text, *_lines(node)), "containers": _chain(path, text, facts, node), **_kind(node)}


def _kind(node: dict[str, Any]) -> dict[str, str]:
    return {"type": node["kind"]}


def _ref(path: str, fact: dict[str, Any]) -> str:
    return code_ref(path, "" if fact["kind"] == "module" else fact["qualified_name"])


def _lines(fact: dict[str, Any]) -> tuple[int, int]:
    return int(fact["span"]["start_line"]), int(fact["span"]["end_line"])


def _contains(fact: dict[str, Any], selection: dict[str, Any]) -> bool:
    start, end = _lines(fact)
    return start <= selection["start_line"] and selection["end_line"] <= end


def _size(fact: dict[str, Any], selection: dict[str, Any]) -> tuple[int, int, int]:
    start, end = _lines(fact)
    return end - start, -start, end


def _chain(path: str, text: str, facts: list[dict[str, Any]], node: dict[str, Any]) -> list[dict[str, Any]]:
    by_id = {f["id"]: f for f in facts}
    owners, current = [], node
    while True:
        owner = next((r["target"] for r in current.get("relations", []) if r["type"] == "contained-in"), None)
        if owner not in by_id:
            return list(reversed(owners))
        current = by_id[owner]
        owners.append({"ref": _ref(path, current), "kind": current["kind"], "type": current["kind"], "name": current.get("name"),
                       "qualified_name": current.get("qualified_name"), "span": span_of(text, *_lines(current))})


