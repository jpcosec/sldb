"""What a reference lookup or rewrite is about (`referrers`, `rewrite_references`): a tracked
document, named by `name`, `Model/name`, `Model:name` or its path, or else a project graph node
id; several matching documents are an error naming them."""

from __future__ import annotations

from pathlib import Path
from typing import NamedTuple

from sldb.edges.project_graph.project_graph import ProjectGraph
from sldb.stores.doc_ref import matches_doc_ref
from sldb.stores.indexed_documents import indexed_documents
from sldb.stores.store_location import StoreLocation
from sldb.core.exceptions import SLDBDocumentTargetError
from sldb.store.doc_ref_input import doc_ref_of


class Target(NamedTuple):
    """What a target (or a replacement) resolved to: a tracked document, a project node, or neither."""

    given: str
    model: str | None
    name: str | None
    path: str | None
    node_id: str | None

    @property
    def export_id(self) -> str | None:
        """`Model:name` when the target is a tracked document."""
        return f"{self.model}:{self.name}" if self.model else None


def node_of(graph: ProjectGraph, given: str) -> str:
    """The project node `given` names (its id or its path); else `SLDBDocumentTargetError`."""
    if given in graph.nodes.lookup.by_id:
        return given
    node = graph.nodes.lookup.by_path.get(given.strip().strip("/"))
    if node is None:
        raise SLDBDocumentTargetError(f"Unknown document target: {given}")
    return node.id


def resolve_target(location: StoreLocation, graph: ProjectGraph | None, given: str) -> Target:
    """A tracked document first, then a project node id; else `SLDBDocumentTargetError`."""
    found = matching_documents(location.store_path, given)
    if len(found) > 1:
        candidates = ", ".join(f"{d['model']}:{d['name']}" for d in found)
        raise SLDBDocumentTargetError(f"Ambiguous document target: {given} (candidates: {candidates})")
    if found:
        document = found[0]
        return Target(given, document["model"], document["name"], document["path"], node_id_of_path(graph, document["path"]))
    if graph is not None and given in graph.nodes.lookup.by_id:
        return Target(given, None, None, None, given)
    raise SLDBDocumentTargetError(f"Unknown document target: {given}")


def matching_documents(store_path: Path, ref: str) -> list[dict[str, str]]:
    """The tracked documents `ref` names by name, `Model/name`, `Model:name` or tracked path."""
    ref = doc_ref_of(ref.strip().strip("/"))
    return [d for d in indexed_documents(store_path) if matches_doc_ref(ref, d["name"], d["path"], d["model"]) or ref == f"{d['model']}:{d['name']}"]


def node_id_of_path(graph: ProjectGraph | None, path: str) -> str | None:
    """The project node whose file is `path`, when the graph has one."""
    node = graph.nodes.lookup.by_path.get(path) if graph is not None else None
    return node.id if node is not None else None
