"""Start tracking an existing Markdown file as a document of a registered model."""

from __future__ import annotations
from sldb.api.stores.declaration_sync import declare_tracked, project_relative

import difflib
from pathlib import Path

from sldb.api.documents.document_reference import DocumentReference
from sldb.api.model_registry.load_registered_model import load_registered_model
from sldb.api.documents.on_write_gate import check_entering_text
from sldb.api.documents.refuse_structural_noise import refuse_structural_noise
from sldb.api.stores.policy import Policy
from sldb.api.documents.frontmatter_keys import refuse_undeclared_frontmatter
from sldb.api.model_registry.model_reference import resolve_model_ref
from sldb.api.stores.open_store import open_store
from sldb.core.exceptions import SLDBError, SLDBValidationError
from sldb.runtime.validation import extract_model_data, render_model_markdown, validate_model_input_roundtrip
from sldb.store.ops import track_document
from sldb.store.source_read import read_source_text, refuse_unreadable


def track_document_file(store: str | Path | None, model_name: str, path: str | Path, name: str | None = None, pythonpath: str | None = None, force: bool = False, actor: str | None = None, reindex: bool = False, canonical: bool = False) -> DocumentReference:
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
    location = open_store(store)
    registered = load_registered_model(location.store_path, model_name, pythonpath)
    doc_path = _resolve_path(path, location.project_root)
    doc_name = name or doc_path.stem
    text = read_source_text(doc_path)
    canonical_diff = ""
    if canonical:
        text, canonical_diff = _canonical_text(registered.model_type, registered.entry.name, text, doc_path)
    _refuse_unfit(registered.model_type, text, doc_name, location.store_path) if not force else None
    alerts = check_entering_text(location.store_path, registered.model_type, registered.entry.name, doc_name, text, force)
    if canonical and canonical_diff:
        doc_path.write_text(text, encoding="utf-8")
    _track(location.store_path, location.project_root, registered, doc_path, doc_name, pythonpath, force or reindex)
    return DocumentReference(model=registered.entry.name, name=doc_name, path=doc_path, alerts=alerts, canonical_diff=canonical_diff)


def _refuse_both(force: bool, reindex: bool) -> None:
    if reindex and force: raise SLDBError("--reindex and --force cannot be combined: --reindex validates the file, --force skips the round-trip.")


def _resolve_path(raw: str | Path, root: Path) -> Path:
    """The path to track, refused before it is opened when it is a symlink or escapes the root
    (`source_read.refuse_unreadable`): resolving it first would track what it points to."""
    joined = root / Path(raw)
    refuse_unreadable(root, joined)
    return joined.resolve()


def _track(sp: Path, root: Path, registered, doc_path: Path, doc_name: str, pythonpath: str | None, force: bool) -> None:
    track_document(sp, root, registered.store_index, registered.model_type, registered.entry, doc_path, doc_name, resolve_model_ref, pythonpath, force)
    declare_tracked(sp, root, registered.entry.name, project_relative(root, doc_path), doc_name)


def _canonical_text(model_type: type, model_name: str, text: str, doc_path: Path) -> tuple[str, str]:
    """The canonical render of the payload extracted from `text`, and the unified diff against it.

    Extraction runs on the original hand-written text; an unextractable payload refuses here,
    before anything is written. Validation of the render happens in `_refuse_unfit`, also before
    the caller rewrites the file.
    """
    try:
        payload = extract_model_data(model_type, text)
    except Exception as exc:  # noqa: BLE001 - the CLI reports the extraction failure as the refusal
        raise SLDBValidationError(f"error: cannot extract {doc_path} as {model_name}: {exc}") from exc
    rendered = render_model_markdown(model_type, payload)
    diff = "".join(difflib.unified_diff(text.splitlines(keepends=True), rendered.splitlines(keepends=True), fromfile=str(doc_path), tofile=f"{doc_path} (canonical)"))
    return rendered, diff


def _refuse_unfit(model_type: type, text: str, doc_name: str, store_path: Path) -> None:
    """Refuse a text that does not round-trip, or carries noise or frontmatter the model does not declare."""
    _check_roundtrip(model_type, text)
    refuse_structural_noise(model_type, text, doc_name, Policy.of_store(store_path))
    refuse_undeclared_frontmatter(model_type, text, doc_name)


def _check_roundtrip(model_type: type, text: str) -> None:
    """Refuse a file that does not extract and re-render identically under the model."""
    valid, details = validate_model_input_roundtrip(model_type, text)
    if not valid:
        raise SLDBValidationError("Idempotency fail", details)
