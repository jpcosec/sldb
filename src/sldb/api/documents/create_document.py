"""Render a payload to a new Markdown file and track it as a document of a registered model."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sldb.api.documents.doc_anchor_pinning import pin_payload, pin_provenance
from sldb.api.documents.document_reference import DocumentReference
from sldb.api.documents.provenance_stamp import stamped
from sldb.api.documents.transaction_state import active_state
from sldb.api.edges.state_machine import refuse_untaken_change
from sldb.api.model_registry.load_registered_model import load_registered_model
from sldb.api.model_registry.model_reference import resolve_model_ref
from sldb.api.stores.declaration_sync import declare_tracked, project_relative
from sldb.api.stores.open_store import open_store
from sldb.api.stores.store_fingerprint import require_store_hash
from sldb.core.exceptions import SLDBDocumentTargetError
from sldb.store.io import store_lock
from sldb.store.ops import track_document
from sldb.store.source_guard import (
    READ_CODES,
    read_source_bytes,
    write_source_bytes,
    write_source_text,
)
from sldb.store.source_read import SYMLINK
from sldb.api.documents.create_admission import admit_new, rendered_payload


def create_document(store: str | Path | None, model_name: str, path: str | Path, payload: dict[str, Any], name: str | None = None, pythonpath: str | None = None, actor: str | None = None, expected_store_hash: str | None = None, via: str | None = None, authority: str | None = None) -> DocumentReference:
    """Write the Markdown a model renders from `payload` and start tracking it.

    Args:
        store: The store to track in (path, alias, or None to discover it).
        model_name: Registered model name, or `alias:ModelName` for a linked store's model.
        path: The Markdown file to write (parents are created, an existing file is
            overwritten); a relative path is relative to the project root, not the cwd.
        payload: The document's field values; it has no fixed schema beyond the model's own.
        name: Document name; defaults to the file stem.
        pythonpath: Directory to import the model module from.
        actor: Optional caller label, stamped into the document's provenance block.
        via: Optional provenance `via` label; `create_document` when omitted.
        authority: Optional provenance authority, replacing the model's default.
        expected_store_hash: Optional `StoreFingerprint.store_hash` precondition: checked
            under the store lock (or, inside a `transaction`, within it) before the file is
            written; a mismatch raises `ConflictError` and writes nothing.

    Returns:
        The created document.

    Raises:
        SLDBStoreError: When the model is not registered, or a RuleDoc's subject names a model
            the store does not register.
        SLDBValidationError: When the rendered Markdown does not round-trip under the model,
            or when it carries headings the model does not declare; nothing is written then.
        If tracking itself fails after the write, the written file is removed (or the file it
            overwrote is restored) before the error propagates.

    Unpinned `doc:Model:name` anchors in `__doc_anchors__` fields and in the provenance `from:`
    are pinned with the target's contract hash before writing, as `save_document_payload` does
    (GO07); an untracked target leaves the value as it is.
    """
    state = active_state(store)
    location = state.location if state is not None else open_store(store)
    if expected_store_hash is not None and state is None:
        with store_lock(location.store_path, wait=True):
            require_store_hash(location.store_path, expected_store_hash)
            return _create(location, model_name, path, payload, name, pythonpath, actor, state, via, authority)
    require_store_hash(location.store_path, expected_store_hash)
    return _create(location, model_name, path, payload, name, pythonpath, actor, state, via, authority)


def _write_and_track(location: Any, registered: Any, rendered: str, doc_path: Path, doc_name: str, pythonpath: str | None, deferred: bool, stamp: tuple) -> None:
    """Write the rendered file and track it; when tracking fails the file goes back to what it was."""
    actor, via, authority = stamp
    prior = read_source_bytes(doc_path) if doc_path.is_file() else None
    _write(location.store_path, registered.model_type, rendered, doc_path, actor, via, authority)
    try:
        _track(location.store_path, location.project_root, registered, doc_path, doc_name, pythonpath, defer_derived=deferred)
    except Exception:
        _restore(doc_path, prior)
        raise


def _restore(doc_path: Path, prior: bytes | None) -> None:
    """Put a file back as it was before the write: its old bytes, or gone."""
    if prior is None:
        doc_path.unlink(missing_ok=True)
    else:
        write_source_bytes(doc_path, prior)


def _create(location: Any, model_name: str, path: str | Path, payload: dict[str, Any], name: str | None, pythonpath: str | None, actor: str | None, state: Any, via: str | None = None, authority: str | None = None) -> DocumentReference:
    registered = load_registered_model(location.store_path, model_name, pythonpath)
    payload = pin_payload(location.store_path, registered.model_type, payload)
    rendered = rendered_payload(location, registered.model_type, payload, pythonpath)
    doc_path = _resolve_path(path, location.project_root)
    doc_name = name or doc_path.stem
    refuse_untaken_change(registered.model_type, f"{registered.entry.name}:{doc_name}", None, payload)
    deferred = state is not None and state.defer_reindex
    alerts = admit_new(location.store_path, registered, rendered, doc_name, payload, state if deferred else None)
    _write_and_track(location, registered, rendered, doc_path, doc_name, pythonpath, deferred, (actor, via, authority))
    return DocumentReference(model=registered.entry.name, name=doc_name, path=doc_path, alerts=alerts)


def _resolve_path(raw: str | Path, root: Path) -> Path:
    """The new document's path, resolved; a symlink there is refused BEFORE resolving (the write
    would go where it points). A plain path outside the project is still created (spec2viz)."""
    raw_path = Path(raw) if Path(raw).is_absolute() else root / raw
    if raw_path.is_symlink():
        raise SLDBDocumentTargetError(f"[{READ_CODES[SYMLINK]}] {raw}: the path is a symlink; sldb does not write it")
    return raw_path.resolve()


def _write(sp: Path, model_type: type, rendered: str, doc_path: Path, actor: str | None, via: str | None = None, authority: str | None = None) -> None:
    """Stamp the provenance, pin its `from:` anchors and write the file, parents created."""
    doc_path.parent.mkdir(parents=True, exist_ok=True)
    write_source_text(doc_path, pin_provenance(sp, stamped(rendered + "\n", model_type, via or "create_document", actor, authority=authority)))


def _track(sp: Path, root: Path, registered, doc_path: Path, doc_name: str, pythonpath: str | None, *, defer_derived: bool = False) -> None:
    track_document(sp, root, registered.store_index, registered.model_type, registered.entry, doc_path, doc_name, resolve_model_ref, pythonpath, defer_derived=defer_derived)
    declare_tracked(sp, root, registered.entry.name, project_relative(root, doc_path), doc_name)


