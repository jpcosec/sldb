"""The grouping of a store's anchors by the source file each one reads: one light record per
anchor (name, path, root, source key), built in a streaming pass that drops every payload,
so each source file is read and parsed once for all its anchors and freed with its group."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from sldb.api.anchors.anchor_stream import anchor_at, anchor_roster
from sldb.api.anchors.selection_sections import parse_text_ref
from sldb.models.code_ref import parse_code_ref


@dataclass(frozen=True)
class AnchorLight:
    """One anchor without its payload: enough to find it again and to know its source file."""

    name: str
    path: str
    root: Path
    key: tuple[str, ...]


def source_key(name: str, root: Path, payload: dict[str, Any]) -> tuple[str, ...]:
    """The source one anchor reads: `("code", root, path)`, `("text", root, path)`, or its own
    `("invalid", name)` when the ref names neither (no file is read for those)."""
    ref = str(payload.get("ref", ""))
    if (code := parse_code_ref(ref)) is not None:
        return ("code", str(root), code[0])
    if (text := parse_text_ref(ref)) is not None:
        return ("text", str(root), text[0])
    return ("invalid", name)


def plan_groups(store: str | Path | None, pythonpath: str | None) -> tuple[Path, Any, dict[str, Any], dict[tuple[str, ...], list[AnchorLight]], list[str]]:
    """`(store_path, class, entry by path, groups by source key, names in roster order)`:
    one streaming pass over the anchor documents, holding only the light records."""
    store_path, cls, entries = anchor_roster(store, pythonpath)
    groups: dict[tuple[str, ...], list[AnchorLight]] = {}
    order: list[str] = []
    for entry in entries:
        if (doc := anchor_at(store_path, cls, entry.name, entry.path)) is not None:
            _add(groups, order, doc)
    return store_path, cls, {e.path: e.name for e in entries}, groups, order


def _add(groups: dict, order: list, doc: Any) -> None:
    light = AnchorLight(doc.name, doc.path, doc.root, source_key(doc.name, doc.root, doc.payload))
    groups.setdefault(light.key, []).append(light)
    order.append(doc.name)
