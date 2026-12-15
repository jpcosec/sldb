"""Start tracking an existing Markdown file as a document of a registered model.

The steps (locating, checking and writing the file) live in `track_file_steps`."""
from __future__ import annotations

from pathlib import Path

from sldb.stores.documents.document_reference import DocumentReference
from sldb.stores.documents.track_file_steps import checked_entering, deferred_by_transaction, located, refuse_both, text_to_track, track, write_canonical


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
    refuse_both(force, reindex)
    location, registered, doc_path = located(store, model_name, path, pythonpath)
    doc_name, text, canonical_diff = name or doc_path.stem, *text_to_track(registered, doc_path, canonical)
    alerts = checked_entering(location.store_path, registered, doc_name, text, force)
    write_canonical(doc_path, text, canonical_diff)
    deferred = defer_derived or deferred_by_transaction(location.store_path, registered)
    track(location.store_path, location.project_root, registered, doc_path, doc_name, pythonpath, force or reindex, defer_derived=deferred, defer_declaration=defer_declaration)
    return DocumentReference(model=registered.entry.name, name=doc_name, path=doc_path, alerts=alerts, canonical_diff=canonical_diff)
