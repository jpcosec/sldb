"""An edge end that points inside a document (`source_path` / `target_path`, AD06) must name
something the document has: a value at that path of its payload, or a section of it."""

from __future__ import annotations

from typing import Any

from sldb.store.models import EdgeNodeRecord, EdgeRecord

_ENDS = (("source", "source_path"), ("target", "target_path"))


def missing_paths(nodes: dict[str, EdgeNodeRecord], e: EdgeRecord) -> list[str]:
    """One message per end whose path names nothing in its document."""
    where = f"edge {e.source} -[{e.relation}]-> {e.target}"
    found = []
    for end, key in _ENDS:
        node_id, path = getattr(e, end), e.metadata.get(key)
        if path and node_id in nodes and not _holds(nodes, node_id, path):
            found.append(f"{where}: {end} path '{path}' does not exist in the document")
    return found


def _holds(nodes: dict[str, EdgeNodeRecord], node_id: str, path: str) -> bool:
    if path.startswith("#"):
        return _has_section(nodes, node_id, path[1:])
    value: Any = nodes[node_id].payload
    for segment in path.split("/"):
        found, value = _step(value, segment)
        if not found:
            return False
    return True


def _step(value: Any, segment: str) -> tuple[bool, Any]:
    if isinstance(value, dict) and segment in value:
        return True, value[segment]
    if isinstance(value, list) and segment.isdigit() and int(segment) < len(value):
        return True, value[int(segment)]
    return False, None


def _has_section(nodes: dict[str, EdgeNodeRecord], node_id: str, section: str) -> bool:
    """A section path of the grammar starts below the document's title; the index's section
    ids start at it (`doc#<title>/<path>`): either form names the section."""
    prefix = f"{node_id}#"
    return any(i[len(prefix):] == section or i[len(prefix):].partition("/")[2] == section for i in nodes if i.startswith(prefix))
