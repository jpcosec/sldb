"""Find a tracked document by name or path across a store's models.

Moved here from the CLI layer, which imports it from here.
"""

from __future__ import annotations

from pathlib import Path

from sldb.core.exceptions import SLDBError
from sldb.store import documents_hash
from sldb.store.io import load_models_index
from sldb.store.io.shards import load_document_shard
from sldb.store.layout import documents_shard_path
from sldb.store.models.document_entry import DocumentEntry
from sldb.store.models.model_entry import ModelEntry
from sldb.store.models.models_index import ModelsIndex
from sldb.store.models.store_index import StoreIndex
from sldb.store.doc_ref_input import doc_ref_of


def find_doc(sp: Path, root: Path, idx: StoreIndex, doc_ref: str) -> tuple[ModelEntry, ModelsIndex, DocumentEntry]:
    """The model entry, models index and document entry of a tracked document.

    `doc_ref` is usually a name: one cheap shard check per model. It may also be
    `Model/name` (or the node id `Model:name`), which restricts the check to that model so two homonyms in
    different models resolve each to its own; only when the prefix names a
    registered model is it read as a selector, so a tracked path keeps
    resolving as before. A path may be given as the store recorded it
    (relative to the project root) or absolute. Falling back to a match
    by path uses this operation's own cached entries (PLAN 15 capa 8: a doc found by name
    never pays for that; a fallback within an already-composed operation pays nothing new).

    Raises:
        SLDBError: When no model tracks a document with that name or path. When
            the ref is a file that exists on disk but is not tracked, the message
            names `docs track` as the missing step (e.g. `docs update <ruta>`).
    """
    doc_ref = doc_ref_of(doc_ref)
    # `Model/name` first; with no shard under that model, a tracked path whose first segment
    # happens to name a model still resolves by name or by path below.
    found = _by_scoped_name(sp, idx, doc_ref) or _by_name(sp, idx, doc_ref) or _by_path(sp, root, idx, doc_ref)
    if found is None:
        raise SLDBError(_not_found_message(root, doc_ref))
    m_entry, doc = found
    return m_entry, load_models_index(root / m_entry.models_index), doc


def _by_scoped_name(sp: Path, idx: StoreIndex, doc_ref: str) -> tuple[ModelEntry, DocumentEntry] | None:
    """The document `Model/name` names, when it is written so and that model has it."""
    scoped = _model_scoped(idx, doc_ref)
    if scoped is None:
        return None
    m_entry, bare = scoped
    doc = load_document_shard(documents_shard_path(sp, m_entry.name, bare))
    return (m_entry, doc) if doc is not None else None


def _by_name(sp: Path, idx: StoreIndex, doc_ref: str) -> tuple[ModelEntry, DocumentEntry] | None:
    """The first model holding a document named `doc_ref`."""
    for m_entry in idx.models:
        if (doc := load_document_shard(documents_shard_path(sp, m_entry.name, doc_ref))) is not None:
            return m_entry, doc
    return None


def _by_path(sp: Path, root: Path, idx: StoreIndex, doc_ref: str) -> tuple[ModelEntry, DocumentEntry] | None:
    """The document tracked at the path `doc_ref` names."""
    recorded = _as_recorded(root, doc_ref)
    for m_entry in idx.models:
        if doc := next((d for d in documents_hash.entries_of(sp, m_entry.name) if d.path == recorded), None):
            return m_entry, doc
    return None


def _model_scoped(idx: StoreIndex, doc_ref: str) -> tuple[ModelEntry, str] | None:
    """(`Model/name` or `Model:name` -> (that model's entry, bare name)) when the prefix is a
    registered model: the same two forms `matches_doc_ref` accepts, so a node id that
    `take_transition` or the graph hands back resolves in a transaction too."""
    for sep in ("/", ":"):
        model, separator, bare = doc_ref.partition(sep)
        if not separator or not bare:
            continue
        entry = next((m for m in idx.models if m.name == model), None)
        if entry is not None:
            return entry, bare
    return None


def _not_found_message(root: Path, doc_ref: str) -> str:
    """The not-found error: naming `docs track` when the ref is an untracked file on disk."""
    if _existing_file(root, doc_ref) is None:
        return f"Doc '{doc_ref}' not found."
    return (f"Doc '{doc_ref}' not found: the file exists on disk but is not tracked; "
            f"register it first with `sldb docs track {doc_ref} --model <Model>`.")


def _existing_file(root: Path, doc_ref: str) -> Path | None:
    """The file `doc_ref` names, resolved against the project root or as given."""
    candidates = [root / _as_recorded(root, doc_ref), Path(doc_ref)]
    return next((p for p in candidates if p.is_file()), None)


def _as_recorded(root: Path, doc_ref: str) -> str:
    """`doc_ref` as the store records a path: relative to the project root, when it is under it."""
    path = Path(doc_ref)
    if not path.is_absolute():
        return doc_ref
    try:
        return path.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        return doc_ref
