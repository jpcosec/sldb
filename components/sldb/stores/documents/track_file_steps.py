"""The steps of tracking a file (`track_document_file`): locating and checking it,
and writing it into the store — with the derived rebuilds and the declaration
either done here or deferred to the caller."""
from __future__ import annotations

from pathlib import Path
from typing import Any

from sldb.stores.documents.on_write_gate import check_entering_text
from sldb.stores.documents.track_checks import canonical_text, refuse_unfit
from sldb.stores.documents.transaction_state import active_state
from sldb.stores.schema.model_registry.load_registered_model import load_registered_model
from sldb.stores.schema.model_registry.model_reference import resolve_model_ref
from sldb.stores.declaration_sync import declare_tracked, project_relative
from sldb.stores.open_store import open_store
from sldb.core.exceptions import SLDBError
from sldb.store.ops import track_document
from sldb.store.source_read import read_source_text, refuse_unreadable


def checked_entering(store_path: Path, registered: Any, doc_name: str, text: str, force: bool) -> list[dict[str, Any]]:
    """Refuse a text its model does not fit (unless `force`); the alerts of the rules on entering."""
    if not force:
        refuse_unfit(registered.model_type, text, doc_name, store_path)
    return check_entering_text(store_path, registered.model_type, registered.entry.name, doc_name, text, force)


def text_to_track(registered: Any, doc_path: Path, canonical: bool) -> tuple[str, str]:
    """`(text, diff)`: the file's text, or with `canonical` its render and the diff to it."""
    text = read_source_text(doc_path)
    return canonical_text(registered.model_type, registered.entry.name, text, doc_path) if canonical else (text, "")


def located(store: str | Path | None, model_name: str, path: str | Path, pythonpath: str | None):
    """The opened store, the registered model and the file's resolved path."""
    location = open_store(store)
    return location, load_registered_model(location.store_path, model_name, pythonpath), resolve_path(path, location.project_root)


def write_canonical(doc_path: Path, text: str, canonical_diff: str | None) -> None:
    """Rewrite the file with its canonical render, only when the render differs."""
    if canonical_diff:
        doc_path.write_text(text, encoding="utf-8")


def refuse_both(force: bool, reindex: bool) -> None:
    if reindex and force: raise SLDBError("--reindex and --force cannot be combined: --reindex validates the file, --force skips the round-trip.")


def resolve_path(raw: str | Path, root: Path) -> Path:
    """The path to track, refused before it is opened when it is a symlink or escapes the root
    (`source_read.refuse_unreadable`): resolving it first would track what it points to."""
    joined = root / Path(raw)
    refuse_unreadable(root, joined)
    return joined.resolve()


def deferred_by_transaction(store_path: Path, registered: Any) -> bool:
    """Whether an open deferring transaction takes this track's derived rebuilds to its commit."""
    state = active_state(store_path)
    if state is None or not state.defer_reindex:
        return False
    state.pending_models[registered.entry.name] = (registered.entry, registered.model_type)
    return True


def track(sp: Path, root: Path, registered, doc_path: Path, doc_name: str, pythonpath: str | None, force: bool, *, defer_derived: bool = False, defer_declaration: bool = False) -> None:
    track_document(sp, root, registered.store_index, registered.model_type, registered.entry, doc_path, doc_name, resolve_model_ref, pythonpath, force, defer_derived=defer_derived)
    if not defer_declaration:
        declare_tracked(sp, root, registered.entry.name, project_relative(root, doc_path), doc_name)
