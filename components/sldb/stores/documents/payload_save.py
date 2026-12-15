"""Write a whole payload back to a tracked document: render, round-trip, rehash, reindex."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sldb.stores.documents.doc_anchor_pinning import pin_payload
from sldb.stores.documents.document_reference import DocumentReference
from sldb.stores.documents.lossy_overwrite import refuse_lossy_overwrite
from sldb.stores.documents.payload_save_steps import (
    check_rules_on_write,
    load_document_entry,
    load_model_indexes,
    model_class,
    render_checked,
    save_document_indexes,
    write_rendered_document,
)
from sldb.stores.rules.rule_writes import refuse_unknown_family
from sldb.stores.open_store import open_store
from sldb.stores.store_fingerprint import require_store_hash
from sldb.store.io import store_lock


def save_document_payload(store: str | Path | None, model_name: str, document_name: str, payload: dict[str, Any], pythonpath: str | None = None, actor: str | None = None, expected_store_hash: str | None = None, via: str | None = None, authority: str | None = None, defer_derived: bool = False) -> DocumentReference:
    """Replace a tracked document's content with the Markdown rendered from `payload`.

    Args:
        store: The store tracking the document (path, alias, or None to discover it).
        model_name: Registered model name of the document.
        document_name: Tracked document name.
        payload: The complete new payload; it has no fixed schema beyond the model's own.
        pythonpath: Directory to import the model module from; the store's project root
            is tried next, since a linked store's models import from where it lives.
        actor: Optional caller label, stamped into the document's provenance block.
        via: Optional provenance `via` label; `save_document_payload` when omitted.
        authority: Optional provenance authority, replacing the previous block's or model's.
        expected_store_hash: Optional `StoreFingerprint.store_hash` precondition: the write
            proceeds only while the store root still matches, checked under the store lock
            (or, inside a `transaction`, within it) before anything is written; a mismatch
            raises `ConflictError` and writes nothing.

    Returns:
        The document written; its `alerts` carry the `on_write` alerts of the write.

    Raises:
        SLDBPayloadSaveError: When the model or document is not registered, or the rendered
            Markdown does not round-trip back to the payload.
        SLDBValidationError: When the file's current text carries headings or frontmatter keys the
            model does not declare (the write would lose them); nothing is written.
        SLDBStoreError: When a RuleDoc's subject names a model the store does not register.
        SLDBRuleViolationError: When an `on_write` rule of severity error fails on the payload
            (after its anchors are pinned); nothing is written.
        defer_derived: Leave the model summary and the derived indexes to the caller, who
            rebuilds them once for the whole batch (`flush_deferred_indexes`); the `on_write`
            rules still run now unless the caller queues them with `deferring_rules`. Inside a
            `transaction(defer_reindex=True)` both are deferred
            to its commit whether this is set or not.
    """
    from sldb.stores.documents.transaction_state import active_state

    state = active_state(store)
    location = state.location if state is not None else open_store(store)
    if expected_store_hash is not None and state is None:
        with store_lock(location.store_path, wait=True):
            require_store_hash(location.store_path, expected_store_hash)
            return _saved(location, model_name, document_name, payload, pythonpath, actor, state, via, authority, defer_derived)
    require_store_hash(location.store_path, expected_store_hash)
    return _saved(location, model_name, document_name, payload, pythonpath, actor, state, via, authority, defer_derived)


def _saved(location: Any, model_name: str, document_name: str, payload: dict[str, Any], pythonpath: str | None, actor: str | None, state: Any, via: str | None = None, authority: str | None = None, defer_derived: bool = False) -> DocumentReference:
    idx, m_entry, m_idx = load_model_indexes(location.store_path, location.project_root, model_name)
    doc_entry = load_document_entry(location.store_path, m_entry.name, document_name)
    model_type = model_class(m_entry.model_ref, pythonpath, location.project_root)
    alerts = _save(location, idx, m_idx, m_entry, doc_entry, model_type, payload, pythonpath, actor, state, via, authority, defer_derived)
    return DocumentReference(model=m_entry.name, name=doc_entry.name, path=location.project_root / doc_entry.path, alerts=alerts)


def _on_write(store_path: Path, state: Any, m_entry: Any, doc_entry: Any, model_type: Any, payload: dict[str, Any], deferred: bool) -> list[dict[str, Any]]:
    """The `on_write` alerts now; or, in a deferred transaction, queue the write for its commit."""
    from sldb.stores.documents.on_write_gate import queue_rule_check

    node = f"{m_entry.name}:{doc_entry.name}"
    if not deferred and queue_rule_check(model_type, node, payload):
        return []
    if not deferred:
        return check_rules_on_write(store_path, model_type, node, payload)
    state.pending_writes.append((model_type, node, payload))
    state.pending_models[m_entry.name] = (m_entry, model_type)
    return []


def _save(location, idx, m_idx, m_entry, doc_entry, model_type, payload, pythonpath, actor, state=None, via=None, authority=None, defer_derived: bool = False) -> list[dict[str, Any]]:
    payload = pin_payload(location.store_path, model_type, payload)
    _refuse_state_change(location.project_root, doc_entry, model_type, f"{m_entry.name}:{doc_entry.name}", payload)
    deferred = state is not None and state.defer_reindex
    alerts = _on_write(location.store_path, state, m_entry, doc_entry, model_type, payload, deferred)
    rendered = render_checked(model_type, payload, location.project_root)
    refuse_lossy_overwrite(location.store_path, location.project_root, doc_entry, model_type, rendered)
    refuse_unknown_family(location.store_path, model_type, payload, pythonpath)
    write_rendered_document(location.project_root, doc_entry, model_type, rendered, via=via or "save_document_payload", actor=actor, store_path=location.store_path, authority=authority)
    save_document_indexes(location.store_path, location.project_root, idx, m_idx, m_entry, doc_entry, pythonpath, model_type, defer_derived=deferred or defer_derived)
    return alerts


def _refuse_state_change(root: Path, doc_entry: Any, model_type: type, node: str, payload: dict[str, Any]) -> None:
    """A model with `__state_machine__` moves its state only by `take_transition`: the payload on
    disk is read only for such a model (`state_machine.refuse_untaken_change`)."""
    from sldb.stores.documents.extract_payload import extract_payload
    from sldb.stores.state_machine import machine_of, refuse_untaken_change

    if machine_of(model_type) is None:
        return
    path = root / doc_entry.path
    before = extract_payload(model_type, path.read_text(encoding="utf-8")) if path.is_file() else None
    refuse_untaken_change(model_type, node, before, payload)
