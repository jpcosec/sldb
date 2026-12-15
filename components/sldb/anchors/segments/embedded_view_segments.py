"""Un ``![[ViewDoc:x]]`` / ``![[SpecDoc:x]]`` en el texto de un campo como segmento propio."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from sldb.anchors.segments.segment_display import display_of
from sldb.anchors.segments.segment_enrichment import resolve_projection_ref

EMBED = re.compile(r"!\[\[(ViewDoc|SpecDoc):([^\]\n]+)\]\]")


def embedded_view_nodes(node: dict[str, Any], text: str, store_path: Path | None, pythonpath: str | None) -> list[dict[str, Any]]:
    """Los segmentos de los embeds de vista escritos en el texto de un campo."""
    if node["type"] != "field" or store_path is None:
        return []
    return [_embed_node(node, text, m, i, store_path, pythonpath) for i, m in enumerate(EMBED.finditer(node["text"]))]


def _embed_node(node: dict[str, Any], text: str, match: re.Match[str], index: int, store_path: Path, pythonpath: str | None) -> dict[str, Any]:
    ref, kind, name = _ref_of(match)
    start, end = node["start"] + match.start(), node["start"] + match.end()
    base = {**_base(text, start, end), "source": _source(kind, name, ref), "ref": ref, "ref_index": index}
    return {**base, "projection": resolve_projection_ref(store_path, pythonpath, ref), "children": [], "_order": -1 - index}


def _ref_of(match: re.Match[str]) -> tuple[str, str, str]:
    name = match.group(2).strip().strip("`")
    return f"{match.group(1)}:{name}", match.group(1), name


def _base(text: str, start: int, end: int) -> dict[str, Any]:
    return {"type": "composition", "start": start, "end": end, "text": text[start:end], "path": "",
            "marker": "compose", "traits": [], "editable": False, "display": display_of(text, start, end)}


def _source(kind: str, name: str, ref: str) -> dict[str, Any]:
    return {"doc": name, "path": ref, "model": kind, "field": None}
