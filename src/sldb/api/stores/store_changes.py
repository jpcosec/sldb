"""Read-only store changes: stale shards and hand-edited data, without absorbing either.

Opening a store re-indexes a valid hand edit (`stale_refresh` on open), so a caller that
reports what moved must ask before anything opens the store. This operation resolves the
store with `read_store` (never `open_store`, so no hook runs), reads the diagnosis and the
composed edge index as they stand, and writes nothing to the index: the store fingerprint a
caller held before the call is the one it holds after. For a stale document (its shard is
gone or behind the file) the composed index drops the edges pointing at it as dangling; the
shards themselves still record them, so its incoming edges are recovered from those.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sldb.api.edges.edge_reading import model_type_of
from sldb.api.model_registry.model_reference import resolve_model_ref
from sldb.api.stores.read_store import read_store
from sldb.api.stores.resolve_indexed_document import indexed_model_bases
from sldb.api.stores.store_check import derived_prefixes
from sldb.ports.command_scope import command_scope
from sldb.store.diagnostics import diagnose_store
from sldb.store.diagnostics_models.diagnosis_note import DiagnosisNote
from sldb.store.edge_index.compose import compose_edge_index
from sldb.store.edge_index.resolve_context import normalized_ref
from sldb.store.edge_index.shard_reading import read_store_contributions
from sldb.store.models import EdgeRecord

_DOCUMENT = "sldb://document/"


def store_changes(store: str | Path | None = None, project_root: Path | None = None, pythonpath: str | None = None) -> dict[str, Any]:
    """What moved in a store, read-only: stale documents, data mutations, and the edges into the stale.

    Args:
        store: The store (path, alias, or None to discover it, read-only).
        project_root: The root the tracked paths resolve against; by default the store's own.
        pythonpath: Directory to import the store's model modules from.

    Returns:
        `{stale, data_mutation, incoming_edges}`: `stale` holds the export ids the composed
        edge index names (a shard missing or behind its file, a contract since changed);
        `data_mutation` names each document whose extracted fields moved since it was indexed
        (`{model, name, export_id, path, changed_fields}`); `incoming_edges` maps each stale
        export id to the serialized edges pointing at it, recovered from the shards the
        composed index drops as dangling while its document has no node.

    Nothing is refreshed, absorbed or written: a later `open_store` re-indexes a valid hand
    edit as usual, and does not change what this call reported.
    """
    location = read_store(store)
    root = Path(project_root) if project_root else location.project_root
    store_path = location.store_path
    diagnosis = diagnose_store(store_path, resolve_model_ref, root, pythonpath=pythonpath, derived=derived_prefixes(store_path))
    with command_scope():  # in memory only: composing must not leave a kept index on disk
        stale = compose_edge_index(store_path, include_linked=False, model_type_of=model_type_of).stale
    mutations, paths = _diagnosed(diagnosis)
    return {"stale": list(stale), "data_mutation": mutations, "incoming_edges": _incoming(store_path, stale, paths)}


def _diagnosed(diagnosis: Any) -> tuple[list[dict[str, Any]], dict[str, str]]:
    """(the documents whose data moved, export id -> tracked path for every diagnosed document)."""
    mutations: list[dict[str, Any]] = []
    paths: dict[str, str] = {}
    for model in diagnosis.models:
        for doc in model.documents:
            export_id = f"{model.name}:{doc.name}"
            paths[export_id] = doc.path
            if doc.note is DiagnosisNote.DATA_MUTATION:
                mutations.append({"model": model.name, "name": doc.name, "export_id": export_id, "path": doc.path, "changed_fields": list(doc.changed_fields)})
    return mutations, paths


def _incoming(store_path: Path, stale: list[str], paths: dict[str, str]) -> dict[str, list[dict[str, Any]]]:
    """Each stale document's incoming edges as its neighbours' shards record them, target read as its document id."""
    wanted = set(stale)
    by_path = {normalized_ref(path): export_id for export_id, path in paths.items()}
    bases_by_model = indexed_model_bases(store_path) if stale else {}
    found: dict[str, list[dict[str, Any]]] = {export_id: [] for export_id in stale}
    parts, _ = read_store_contributions(store_path, frozenset())
    for part in parts:
        for edge in part.edges:
            if (target := _target_of(edge, wanted, by_path, bases_by_model)) is not None:
                found[target].append(_named(edge, target).model_dump())
    return found


def _named(edge: EdgeRecord, export_id: str) -> EdgeRecord:
    """The edge as composed would have left it, pointed at the stale document's node id."""
    target = f"{_DOCUMENT}{export_id}"
    return edge if edge.target == target else edge.model_copy(update={"target": target})


def _target_of(edge: EdgeRecord, stale: set[str], by_path: dict[str, str], bases_by_model: dict[str, list[str]]) -> str | None:
    """The stale document an edge points at, as written in its shard; None when it points elsewhere or nowhere known."""
    if edge.target.startswith(_DOCUMENT) and ":" in edge.target[len(_DOCUMENT):]:
        export_id = edge.target[len(_DOCUMENT):].split("#", 1)[0]
        return export_id if export_id in stale else None
    declared = str(edge.metadata.get("declared") or "")
    if declared:
        if declared in stale:
            return declared
        if (owner := by_path.get(normalized_ref(declared))) in stale:
            return owner
        allowed = [str(m) for m in edge.metadata.get("allowed_models") or []]
        hits = [e for e in stale if e.rsplit(":", 1)[-1] == declared and (not allowed or _allowed_by(e.split(":", 1)[0], allowed, bases_by_model))]
        exact = [e for e in hits if e.split(":", 1)[0] in allowed]
        candidates = exact or hits
        return candidates[0] if len(candidates) == 1 else None
    ref_path = str(edge.metadata.get("ref_path") or "")
    owner = by_path.get(normalized_ref(ref_path)) if ref_path else None
    return owner if owner in stale else None


def _allowed_by(model: str, allowed: list[str], bases_by_model: dict[str, list[str]]) -> bool:
    """Whether `model` is an allowed model or a submodel of one (its bases include an allowed name)."""
    return model in allowed or bool(set(allowed) & set(bases_by_model.get(model, [])))
