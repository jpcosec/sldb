"""The edge violations a batch would introduce, found before anything is written.

The batch is applied in memory to the composed edge index (relation types, relations and new
documents of the batch, in request order, so a relation may lean on another of the same batch)
and the index is validated with the very functions `check_edges` uses
(`validate_edge_index_structured`). Only the violations the batch adds are reported: the ones
the store already had are `check_edges`'s business. Each violation comes out as data —`code`
(`types`, `cardinality`, `condition` or `endpoint`, taken from the structured check, never
parsed from its message), `level`, `message`, `relation` (`source`, `type`, `target` as export
ids) and `relation_doc` (the RelationDoc of the batch behind it, None if the batch has none)."""

from __future__ import annotations

from typing import Any

from sldb.stores.documents.batch_simulation import simulated
from sldb.stores.documents.document_lookup import find_doc
from sldb.stores.edge_reading import load_edge_index
from sldb.stores.store_location import StoreLocation
from sldb.core.exceptions import SLDBError, SLDBValidationError
from sldb.store.edge_index.edge_index import EdgeIndex
from sldb.store.edge_index.node_ids import RELATION_MODEL, RELATION_TYPE_MODEL
from sldb.store.edge_index.validation import (
    EdgeViolation,
    validate_edge_index_structured,
)
from sldb.store.io import load_store_index
from sldb.store.edge_index.node_id_parts import export_of, is_document

_EDGE_MODELS = (RELATION_MODEL, RELATION_TYPE_MODEL)


class EdgeRejection(SLDBValidationError):
    """A batch apply_batch refused whole because its edges violate their relation types.

    `rejections` are the violations as data (see the module docstring); nothing was written."""

    def __init__(self, rejections: list[dict[str, Any]]) -> None:
        self.rejections = list(rejections)
        self.findings = self.rejections
        message = f"{len(self.rejections)} edge violation(s): " + "; ".join(f"{r['relation']['source']} -[{r['relation']['type']}]-> {r['relation']['target']} ({r['code']})" for r in self.rejections)
        super().__init__(message, details={"rejections": self.rejections})


def batch_edge_violations(location: StoreLocation, changes: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """One entry per violation the batch adds (see the module docstring)."""
    changes = [{**c, "model": _model_of(location, c)} for c in changes]
    if not any(c["model"] in _EDGE_MODELS for c in changes):
        return []  # a plain document's creation cannot violate an edge: the index is not even read
    base = load_edge_index(location.store_path, True)
    index, authored, problems = simulated(base, changes)
    if index is base:
        return []
    known = {_known_key(v) for v in _structured(base)}
    found = [v for v in _structured(index) if _known_key(v) not in known]
    return [entry for v in found for entry in _entries(v, authored)] + problems


def _model_of(location: StoreLocation, change: dict[str, Any]) -> str | None:
    """The model a change is over: its own, or the tracked document's (an update or delete names none)."""
    if change.get("model") is not None or change["action"] in ("create", "track"):
        return change.get("model")
    try:
        return find_doc(location.store_path, location.project_root, load_store_index(location.store_path), change["id"])[0].name
    except SLDBError:
        return None


def _structured(index: EdgeIndex) -> list[EdgeViolation]:
    own, linked = validate_edge_index_structured(index)
    return own + linked


def _known_key(v: EdgeViolation) -> tuple[str, str, str, str, str, str]:
    """What makes a violation the same one before and after the batch —everything but its message text."""
    return (v.code, v.source, v.relation, v.target, v.node, v.side)


def _export(node_id: str) -> str:
    return export_of(node_id) if is_document(node_id) else node_id


def _entries(v: EdgeViolation, authored: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    """The entries one structured violation stands for: one per relation of the batch behind it."""
    if v.code == "cardinality":
        return _cardinality(v, authored)
    source, target = _export(v.source), _export(v.target)
    return [_entry(v.code, v.message, _doc_of(authored, source, v.relation, target), source, v.relation, target)]


def _cardinality(v: EdgeViolation, authored: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    node, side = _export(v.node), v.side
    behind = [(n, p) for n, p in authored.items() if p.get("relation_type") == v.relation and p.get("source_id" if side == "targets" else "target_id") == node]
    return [_entry("cardinality", v.message, n, p["source_id"], v.relation, p["target_id"]) for n, p in behind] or [_entry("cardinality", v.message, None, node if side == "targets" else "", v.relation, "" if side == "targets" else node)]


def _doc_of(authored: dict[str, dict[str, Any]], source: str, relation: str, target: str) -> str | None:
    return next((n for n, p in authored.items() if (p.get("source_id"), p.get("relation_type"), p.get("target_id")) == (source, relation, target)), None)


def _entry(code: str, message: str, doc: str | None, source: str, relation: str, target: str) -> dict[str, Any]:
    return {"code": code, "level": "error", "message": message, "relation_doc": doc, "relation": {"source": source, "type": relation, "target": target}}
