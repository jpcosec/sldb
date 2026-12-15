"""Every document anchor of a store against its target now (GO07, anchoring.md §6): one alert
per anchor that is not `intact`. Streaming: documents are read model by model and dropped one
by one, and no composed edge index holding every payload is built or retained."""

from __future__ import annotations

import logging
from functools import lru_cache, partial
from pathlib import Path
from typing import Any

from sldb.stores.edge_reading import model_type_of
from sldb.stores.open_store import open_store
from sldb.core.exceptions import SLDBError, SLDBModelError
from sldb.core.finding import Finding, alert
from sldb.models.anchor_state import AnchorState
from sldb.store import documents_hash
from sldb.store.codec import default_codec
from sldb.store.edge_index.doc_anchor_states import anchor_contract_hash, anchor_state
from sldb.store.io import load_store_index
from sldb.store.layout import project_root
from sldb.store.model_contract import doc_anchor, doc_anchor_fields
from sldb.store.source_read import guarded_text
from sldb.ports.process_caches import register_process_cache

logger = logging.getLogger(__name__)
_ALERTS = (AnchorState.CHANGED.value, AnchorState.LOST.value); Pending = tuple[str, str, str, str, Any]


def check_doc_anchors(store: str | Path | None, pythonpath: str | None = None) -> list[Finding]:
    """The `anchors/doc_{changed,lost}` and `anchors/provenance_{changed,lost}` alerts of the
    store's own documents, by document id; [] when every anchor is intact."""
    store_path, resolver = open_store(store, mode="readonly").store_path.resolve(), _resolver(pythonpath)
    pending: list[Pending] = []
    for model in load_store_index(store_path).models:
        _pending_of_model(store_path, resolver, model, pending)
    current = _current_for(store_path, resolver, pending)
    pending.sort(key=lambda p: p[0])
    return [f for p in pending if (f := _finding(p, current)) is not None]


def _pending_of_model(store_path: Path, resolver: Any, model: Any, pending: list[Pending]) -> None:
    cls = resolver(model.model_ref, project_root(store_path))
    fields = set(doc_anchor_fields(cls))
    for entry in documents_hash.entries_of(store_path, model.name):
        _pending_of_entry(store_path, cls, fields, f"{model.name}:{entry.name}", entry, pending)


def _pending_of_entry(store_path: Path, cls: Any, fields: set, subject: str, entry: Any, pending: list[Pending]) -> None:
    for field, value in _anchor_values(store_path, cls, fields, entry):
        pending.append((subject, entry.path, "doc", field, value))
    for value in (entry.provenance or {}).get("from") or []:
        if isinstance(value, str):
            pending.append((subject, entry.path, "provenance", "from", value))


def _anchor_values(store_path: Path, cls: Any, fields: set, entry: Any) -> list[tuple[str, Any]]:
    """One document's anchored values; a file that no longer extracts contributes none."""
    root = project_root(store_path)
    text = guarded_text(root, root / entry.path) if fields and cls is not None else None
    if text is None:
        return []
    try:
        payload = default_codec.extract(cls, text)
    except (SLDBError, ValueError, OSError) as exc:
        logger.debug("anchors: payload of %s not read: %s", entry.name, exc)
        return []
    return [(f, v) for f, v in _aligned_pairs(payload, fields)]


def _aligned_pairs(payload: dict, fields: set) -> list[tuple[str, Any]]:
    out = []
    for field, value in payload.items():
        if field not in fields:
            continue
        out.extend((field, v) for v in value) if isinstance(value, list) else out.append((field, value))
    return out


def _current_for(store_path: Path, resolver: Any, pending: list[Pending]) -> Any:
    models = {m.name: m.model_ref for m in load_store_index(store_path).models}
    wanted: dict[str, set[str]] = {}
    for p in pending:
        if (parsed := doc_anchor(p[4])) is not None:
            wanted.setdefault(parsed[0].partition(":")[0], set()).add(parsed[0].partition(":")[2])
    hashes = _target_hashes(store_path, resolver, models, wanted)
    return lambda export_id: hashes.get(export_id, (False, None))


def _target_hashes(store_path: Path, resolver: Any, models: dict, wanted: dict) -> dict[str, tuple[bool, str | None]]:
    root = project_root(store_path)
    out: dict[str, tuple[bool, str | None]] = {}
    for model, names in wanted.items():
        entries = {e.name: e for e in documents_hash.entries_of(store_path, model)} if model in models else {}
        cls = resolver(models[model], root) if model in models else None
        for name in names:
            entry = entries.get(name)
            out[f"{model}:{name}"] = (entry is not None, anchor_contract_hash(cls, entry.field_hashes) if entry else None)
    return out


def _finding(pending: Pending, current: Any) -> Finding | None:
    subject, path, family, field, value = pending
    state = anchor_state(value, current)
    if state not in _ALERTS:
        return None
    target = (doc_anchor(value) or (value, None))[0]
    return alert(f"anchors/{family}_{state}", subject, f"{field} -> {target}: {state} ({value})", "", path)


@lru_cache(maxsize=64)
def _resolver(pythonpath: str | None):
    return model_type_of if pythonpath is None else partial(_with_pythonpath, pythonpath)
register_process_cache("stores.check_doc_anchors._resolver", _resolver)


def _with_pythonpath(pythonpath: str, model_ref: str, root: Path):
    from sldb.stores.documents.payload_save_steps import model_class

    try:
        return model_class(model_ref, pythonpath, root)
    except SLDBModelError:
        return model_type_of(model_ref, root)
