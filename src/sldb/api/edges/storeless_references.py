"""`rewrite_references` for a project with no store yet (GD22): the caller passed a project graph
whose root has no `.sldb/` (a desk installed before `init`), so there are no tracked documents
and no fields, only the prose mentions the graph captures. They are rewritten line by line
(`rewritten_text`) into the plain files; prose is never deleted. Which store a graph names and
how a node is resolved live in `referrers.py` (`graph_store`, `node_of`).
"""

from __future__ import annotations

from sldb.api.edges.project_graph.project_graph import ProjectGraph
from sldb.api.edges.referrer import Referrer
from sldb.api.edges.reference_target import Target, node_of
from sldb.api.edges.rewrite_mentions import mention_hits, rewritten_text
from sldb.api.edges.rewrite_report import RewriteReport
from sldb.core.exceptions import SLDBDocumentTargetError


def rewrite_mentions_only(graph: ProjectGraph, target: str, replacement: str | None, *, dry_run: bool = False, excluded_sources: tuple[str, ...] = ()) -> RewriteReport:
    """Rewrite the mentions of `target` (a node id or its path) to name `replacement` in the project's files.

    `replacement` is a node id or path, or text written as given when it names no node.
    `excluded_sources` are paths (or node ids) whose mentions are left alone.
    """
    old = _target(graph, target)
    new = None if replacement is None else _target(graph, replacement, literal=True)
    report = RewriteReport()
    for path, hits in _hits_by_path(graph, old, excluded_sources).items():
        changes, skips = _rewrite_file(graph, path, hits, old, new, dry_run)
        report.changed += changes
        report.skipped += skips
    return report


def _hits_by_path(graph: ProjectGraph, old: Target, excluded_sources: tuple[str, ...]) -> dict[str, list[tuple[Referrer, None]]]:
    """The mentions of `old`, grouped by the file they are in, without the excluded sources."""
    skipped_paths = {_path_of(graph, source) for source in excluded_sources}
    by_path: dict[str, list[tuple[Referrer, None]]] = {}
    for hit in mention_hits(graph, str(old.node_id)):
        if hit[0].source not in skipped_paths:
            by_path.setdefault(hit[0].source, []).append(hit)
    return by_path


def _rewrite_file(graph: ProjectGraph, path: str, hits: list, old: Target, new: Target | None, dry_run: bool) -> tuple[list, list]:
    """`(changes, skips)` of one file's mentions; the file is written unless `dry_run`."""
    file = graph.root / path
    text = file.read_text(encoding="utf-8")
    new_text, changes, skips = rewritten_text(text, graph, path, hits, old, new)
    if not dry_run and new_text != text:
        file.write_text(new_text, encoding="utf-8")
    return changes, skips


def _target(graph: ProjectGraph, given: str, *, literal: bool = False) -> Target:
    """`given` as a project node target; with `literal`, text that names no node is kept as given."""
    try:
        node_id = node_of(graph, given)
    except SLDBDocumentTargetError:
        if not literal:
            raise
        return Target(given, None, None, None, None)
    return Target(given, None, None, graph.nodes.lookup.by_id[node_id].path, node_id)


def _path_of(graph: ProjectGraph, given: str) -> str:
    """The project path `given` names: a node's path, or `given` itself as a path."""
    node = graph.nodes.lookup.by_id.get(given)
    return node.path if node is not None else given.strip().strip("/")
