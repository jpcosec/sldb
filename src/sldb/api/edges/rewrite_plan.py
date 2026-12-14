"""The planning step of `rewrite_references` (GD22): the new payload of each referring document and
the new text of each mentioning file, validated in memory under its model before anything is
written (docs/architecture/references.md). `preexisting_findings` is the baseline the rewrite
tolerates: the `on_write` errors each affected document already had before being rewritten, so
the rewrite is judged only on what it changes (a finding the rewrite introduces still refuses).
"""

from __future__ import annotations

from typing import Any

from sldb.api.documents.document_payload import runtime_document
from sldb.api.edges.project_graph.project_graph import ProjectGraph
from sldb.api.edges.reference_target import Target, matching_documents
from sldb.api.edges.referrers import Hit
from sldb.api.edges.rewrite_mentions import rewritten_text
from sldb.api.edges.rewrite_values import rewritten_payload
from sldb.api.model_registry.load_registered_model import load_registered_model
from sldb.api.rules.builtin_tag_rules import tag_rules
from sldb.api.rules.rules_on_transition import has_rules
from sldb.api.rules.rules_on_write import on_write_errors
from sldb.api.stores.store_location import StoreLocation
from sldb.core.exceptions import SLDBDocumentTargetError, SLDBValidationError
from sldb.runtime.validation import validate_model_data_roundtrip, validate_model_input_roundtrip
from sldb.store.source_guard import aggregate_text

Plan = tuple[str, dict[str, Any], list[dict[str, Any]]]
TextPlan = tuple[str, str, str, list[dict[str, Any]], list[dict[str, Any]]]


def planned_payload(location: StoreLocation, pythonpath: str | None, export_id: str, hits: list[Hit], target: Target, replacement: Target | None) -> Plan:
    """(path, new payload, changes) of one referring document, its payload validated under its model."""
    doc = runtime_document(location.store_path, pythonpath, export_id.replace(":", "/", 1))
    payload, changes = rewritten_payload(dict(doc.payload), [(r, v) for r, v in hits if v is not None], target, replacement)
    _check(export_id, _model_type(location, pythonpath, doc.model_name), payload, None)
    return doc.path, payload, changes


def planned_text(location: StoreLocation, graph: ProjectGraph | None, pythonpath: str | None, path: str, hits: list[Hit], target: Target, replacement: Target | None) -> TextPlan:
    """(path, text, new text, changes, skips) of one mentioning file, a tracked document's new text validated."""
    if (text := aggregate_text(location.project_root, location.project_root / path, path)) is None:
        return path, "", "", [], [{"source": path, "location": None, "reason": "not read: the path resolves outside the project root or is a symlink"}]
    new_text, changes, skips = rewritten_text(text, graph, path, hits, target, replacement)
    for document in matching_documents(location.store_path, path) if new_text != text else []:
        _check(f"{document['model']}:{document['name']}", _model_type(location, pythonpath, document["model"]), None, new_text)
    return path, text, new_text, changes, skips


def preexisting_findings(location: StoreLocation, pythonpath: str | None, export_ids: list[str], mention_paths: list[str]) -> dict[str, list[Any]]:
    """The `on_write` errors the referring (`export_ids`) and mentioning tracked documents already
    have, by node, so the write of the rewrite tolerates exactly those; `{}` when no rule can
    fire (no RuleDoc and no `tag_namespaces`), without reading any document."""
    if not has_rules(location.store_path) and not tag_rules(location.store_path):
        return {}
    nodes: dict[str, Any] = {}
    for node in export_ids + _mentioning_nodes(location, mention_paths):
        _load(nodes, location, pythonpath, node)
    found = {node: on_write_errors(location.store_path, _model_type(location, pythonpath, doc.model_name), node, dict(doc.payload)) for node, doc in nodes.items()}
    return {node: errors for node, errors in found.items() if errors}


def _mentioning_nodes(location: StoreLocation, mention_paths: list[str]) -> list[str]:
    """The `Model:name` of every tracked document in the mentioning files."""
    return [f"{d['model']}:{d['name']}" for path in mention_paths for d in matching_documents(location.store_path, path)]


def _load(nodes: dict[str, Any], location: StoreLocation, pythonpath: str | None, node: str) -> None:
    """`nodes[node] =` its runtime document, unless already there or it does not load: a document
    the rewrite does not write as a document (a mention whose token is gone, a prose-only file)
    needs no baseline, and loading it must not invent a refusal the rewrite did not have."""
    if node in nodes:
        return
    try:
        nodes[node] = runtime_document(location.store_path, pythonpath, node.replace(":", "/", 1))
    except SLDBDocumentTargetError:
        pass


def _model_type(location: StoreLocation, pythonpath: str | None, model: str) -> type:
    return load_registered_model(location.store_path, model, pythonpath).model_type


def _check(node: str, model_type: type, payload: dict[str, Any] | None, text: str | None) -> None:
    """The new payload (or text) must validate and round-trip under the model, else `SLDBValidationError` and nothing is written."""
    try:
        valid, details = validate_model_data_roundtrip(model_type, payload) if payload is not None else validate_model_input_roundtrip(model_type, text or "")
    except (ValueError, TypeError) as exc:
        raise SLDBValidationError(f"{node}: the rewritten document does not validate under {model_type.__name__}: {exc}") from exc
    if not valid:
        raise SLDBValidationError(f"{node}: the rewritten document does not round-trip under {model_type.__name__}; nothing written", details)
