"""Start tracking an existing Markdown file as a document of a registered model."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sldb.api.documents.document_reference import DocumentReference
from sldb.api.documents.on_write_gate import check_entering_text
from sldb.api.documents.transaction_state import active_state
from sldb.api.model_registry.load_registered_model import load_registered_model
from sldb.api.model_registry.model_reference import resolve_model_ref
from sldb.api.stores.declaration_sync import declare_tracked, project_relative
from sldb.api.stores.open_store import open_store
from sldb.core.exceptions import SLDBError
from sldb.store.ops import track_document
from sldb.store.source_read import read_source_text, refuse_unreadable
from sldb.api.documents.track_checks import canonical_text, refuse_unfit


def _checked_entering(store_path: Path, registered: Any, doc_name: str, text: str, force: bool) -> list[dict[str, Any]]:
    """Refuse a text its model does not fit (unless `force`); the alerts of the rules on entering."""
    if not force:
        refuse_unfit(registered.model_type, text, doc_name, store_path)
    return check_entering_text(store_path, registered.model_type, registered.entry.name, doc_name, text, force)


def _text_to_track(registered: Any, doc_path: Path, canonical: bool) -> tuple[str, str]:
    """`(text, diff)`: the file's text, or with `canonical` its render and the diff to it."""
    text = read_source_text(doc_path)
    return canonical_text(registered.model_type, registered.entry.name, text, doc_path) if canonical else (text, "")


def track_document_file(store: str | Path | None, model_name: str, path: str | Path, name: str | None = None, pythonpath: str | None = None, force: bool = False, actor: str | None = None, reindex: bool = False, canonical: bool = False, defer_derived: bool = False, defer_declaration: bool = False) -> DocumentReference:
    """Index a Markdown file as a document of a model.

    Args:
        store: The store to track in (path, alias, or None to discover it).
        model_name: Registered model name, or `alias:ModelName` for a linked store's model.
        path: The Markdown file; a relative path is relative to the project root, not the cwd.
        name: Document name; defaults to the file stem.
        pythonpath: Directory to import the model module from.
        force: Track without checking that the file round-trips under the model; a document
            already tracked with this model and name at this same path is re-indexed from the
            file's current content instead of refused (one at another path is still refused: use move).
        actor: Optional caller label; accepted for compatibility, no longer recorded (the journal was retired on 2026-11-04).
        reindex: Like `force` for a document already tracked at this same path (it is re-indexed from the
            file), but the file is validated as in a normal track; if it does not validate the error is
            raised and the index is left as it was. On an untracked document it behaves as track. Not
            combinable with `force`.
        canonical: Extract the payload from the file as written, render it canonically, validate the
            canonical text and, only if everything passes, rewrite the file with the render before
            tracking it; the unified diff between the original and the render comes back in the
            returned reference's `canonical_diff`. A payload that cannot be extracted refuses the
            track and writes nothing.
        defer_derived: Leave the model summary and the derived indexes (semantic, sections,
            edges, store hash) to the caller, who rebuilds them once for the whole batch
            (`flush_deferred_indexes`); inside a `transaction(defer_reindex=True)` they are
            deferred to its commit whether this is set or not.
        defer_declaration: Leave adding the file to the store declaration to the caller, who
            declares the whole batch at once; the document is tracked either way.

    Returns:
        The tracked document.

    Raises:
        SLDBStoreError: When the model is not registered, when the document is already tracked
            and `force` is False, or when it is tracked at another path.
        SLDBValidationError: When the file does not round-trip, or when it carries
            headings the model does not declare, and `force` is False.
        SLDBError: When `reindex` and `force` are both set.
    """
    _refuse_both(force, reindex)
    location, registered, doc_path = _located(store, model_name, path, pythonpath)
    doc_name, text, canonical_diff = name or doc_path.stem, *_text_to_track(registered, doc_path, canonical)
    alerts = _checked_entering(location.store_path, registered, doc_name, text, force)
    _write_canonical(doc_path, text, canonical_diff)
    deferred = defer_derived or _deferred_by_transaction(location.store_path, registered)
    _track(location.store_path, location.project_root, registered, doc_path, doc_name, pythonpath, force or reindex, defer_derived=deferred, defer_declaration=defer_declaration)
    return DocumentReference(model=registered.entry.name, name=doc_name, path=doc_path, alerts=alerts, canonical_diff=canonical_diff)


def _located(store: str | Path | None, model_name: str, path: str | Path, pythonpath: str | None) -> tuple[Any, Any, Path]:
    """The opened store, the registered model and the file's resolved path."""
    location = open_store(store)
    return location, load_registered_model(location.store_path, model_name, pythonpath), _resolve_path(path, location.project_root)


def _write_canonical(doc_path: Path, text: str, canonical_diff: str | None) -> None:
    """Rewrite the file with its canonical render, only when the render differs."""
    if canonical_diff:
        doc_path.write_text(text, encoding="utf-8")


def _refuse_both(force: bool, reindex: bool) -> None:
    if reindex and force: raise SLDBError("--reindex and --force cannot be combined: --reindex validates the file, --force skips the round-trip.")


def _resolve_path(raw: str | Path, root: Path) -> Path:
    """The path to track, refused before it is opened when it is a symlink or escapes the root
    (`source_read.refuse_unreadable`): resolving it first would track what it points to."""
    joined = root / Path(raw)
    refuse_unreadable(root, joined)
    return joined.resolve()


def _deferred_by_transaction(store_path: Path, registered: Any) -> bool:
    """Whether an open deferring transaction takes this track's derived rebuilds to its commit."""
    state = active_state(store_path)
    if state is None or not state.defer_reindex:
        return False
    state.pending_models[registered.entry.name] = (registered.entry, registered.model_type)
    return True


def _track(sp: Path, root: Path, registered, doc_path: Path, doc_name: str, pythonpath: str | None, force: bool, *, defer_derived: bool = False, defer_declaration: bool = False) -> None:
    track_document(sp, root, registered.store_index, registered.model_type, registered.entry, doc_path, doc_name, resolve_model_ref, pythonpath, force, defer_derived=defer_derived)
    if not defer_declaration:
        declare_tracked(sp, root, registered.entry.name, project_relative(root, doc_path), doc_name)


