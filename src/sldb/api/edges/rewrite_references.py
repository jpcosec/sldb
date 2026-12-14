"""`sldb.api.rewrite_references(store, target, replacement, *, transaction=None, dry_run=False,
pythonpath=None, graph=None, excluded_sources=())` (GD22): every incoming reference of `target` (what `referrers` finds) rewritten to
name `replacement`, or removed when it is None, inside one `sldb.api.transaction` of GD24 (the one
given or its own): a write that fails puts every document back (docs/architecture/references.md).
A scalar field takes the new value (None removes it: the model decides whether it may be null); a
list field has the element replaced in place, or dropped, never duplicated; a mention has the
captured text replaced on its line (`rewrite_mentions`) through `replace_text`. Every new payload
and text is validated in memory first; with `dry_run` that is all: nothing is opened for writing
and the `on_write` rules do not run. A real rewrite is judged only on what it changes: the
`on_write` errors an affected document already had before the rewrite are tolerated in its
transaction (see `rewrite_plan.preexisting_findings`), while an error the rewrite itself
introduces still refuses the whole rewrite. `graph` is a project graph built in process, used instead of
the declared one; the documents named in `excluded_sources` are left untouched, fields and mentions.
"""

from __future__ import annotations

from typing import Any

from collections.abc import Iterable
from pathlib import Path

from sldb.api.documents.transaction import Transaction
from sldb.api.edges.project_graph.project_graph import ProjectGraph
from sldb.api.edges.reference_target import Target, resolve_target
from sldb.api.edges.referrers import Hit, document_paths, find_hits, graph_store, is_storeless, optional_graph
from sldb.api.edges.rewrite_plan import planned_payload, planned_text
from sldb.api.edges.rewrite_report import RewriteReport
from sldb.api.edges.rewrite_write import write_planned
from sldb.api.edges.storeless_references import rewrite_mentions_only
from sldb.api.stores.open_store import open_store
from sldb.api.stores.store_location import StoreLocation
from sldb.core.exceptions import SLDBDocumentTargetError


def rewrite_references(store: str | Path | None, target: str, replacement: str | None, *, transaction: Transaction | None = None, dry_run: bool = False, pythonpath: str | None = None, graph: ProjectGraph | None = None, excluded_sources: Iterable[str] = ()) -> RewriteReport:
    """Rewrite (or remove) every reference to `target` (what `referrers` accepts); see the module.

    `replacement` is resolved like `target` (a document keeps each value's form), written as given
    when it names nothing, None to remove. `transaction` is an open one over `store` to join.
    `graph` replaces the declared project graph when given. Each of `excluded_sources` names a
    tracked document like `target` does (`Model:name` and its path exclude the same one); its
    fields and mentions are not rewritten.
    Raises `SLDBDocumentTargetError` (unknown or ambiguous target, ambiguous replacement, an
    excluded source that names no tracked document) and `SLDBValidationError` (a rewritten
    payload or text the model refuses); nothing is written then.
    """
    if is_storeless(store, graph):
        return rewrite_mentions_only(graph, target, replacement, dry_run=dry_run, excluded_sources=tuple(excluded_sources))
    location, graph = _opened(store, graph, dry_run)
    found = resolve_target(location, graph, target)
    new = None if replacement is None else replacement_target(location, graph, replacement)
    fields, mentions = _included_hits(location, graph, found, excluded_sources)
    plans, texts = _planned(location, graph, pythonpath, (found, new), fields, mentions)
    if not dry_run:
        write_planned(location, pythonpath, transaction, graph, (found, new), plans, fields, mentions)
    return RewriteReport(changed=[c for plan in plans for c in plan[2]] + [c for text in texts for c in text[3]], skipped=[s for text in texts for s in text[4]])


def replacement_target(location: StoreLocation, graph: ProjectGraph | None, given: str) -> Target:
    """`given` resolved like a target; when it names nothing it is kept literal (an ambiguous one is still an error)."""
    try:
        return resolve_target(location, graph, given)
    except SLDBDocumentTargetError as exc:
        if "Ambiguous" in str(exc):
            raise
        return Target(given, None, None, None, None)


def excluded_paths(location: StoreLocation, graph: ProjectGraph | None, sources: Iterable[str]) -> set[str]:
    """The tracked paths (relative to the project) of the documents `sources` name; one that names no tracked document is `SLDBDocumentTargetError`."""
    paths: set[str] = set()
    for source in sources:
        resolved = resolve_target(location, graph, source)
        if resolved.path is None:
            raise SLDBDocumentTargetError(f"Excluded source is not a tracked document: {source}")
        paths.add(resolved.path)
    return paths


def _included_hits(location: StoreLocation, graph: ProjectGraph | None, target: Target, excluded_sources: Iterable[str]) -> tuple[dict[str, list[Hit]], dict[str, list[Hit]]]:
    """The field hits by source and the mention hits by path, without the documents `excluded_sources` name."""
    excluded = excluded_paths(location, graph, excluded_sources)
    fields, mentions = _grouped(find_hits(location, target, graph))
    if not excluded:
        return fields, mentions
    paths = document_paths(location.store_path)
    return {source: hits for source, hits in fields.items() if paths.get(source) not in excluded}, {path: hits for path, hits in mentions.items() if path not in excluded}


def _grouped(hits: list[Hit]) -> tuple[dict[str, list[Hit]], dict[str, list[Hit]]]:
    fields: dict[str, list[Hit]] = {}
    mentions: dict[str, list[Hit]] = {}
    for hit in hits:
        (fields if hit[0].origin == "schema" else mentions).setdefault(hit[0].source, []).append(hit)
    return fields, mentions


def _opened(store: str | Path | None, graph: ProjectGraph | None, dry_run: bool) -> tuple[Any, ProjectGraph | None]:
    """The store (read-only for a dry run) and the project graph: the given one, else the declared one."""
    location = open_store(graph_store(store, graph), mode="readonly" if dry_run else "default")
    return location, graph if graph is not None else optional_graph(location.store_path)


def _planned(location: Any, graph: Any, pythonpath: str | None, targets: tuple[Any, Any], fields: dict, mentions: dict) -> tuple[list, list]:
    """`(plans, texts)`: the planned payload of every referring document and the planned text
    of every mentioning file, nothing written."""
    found, new = targets
    plans = [planned_payload(location, pythonpath, export_id, hits, found, new) for export_id, hits in fields.items()]
    return plans, [planned_text(location, graph, pythonpath, path, hits, found, new) for path, hits in mentions.items()]
