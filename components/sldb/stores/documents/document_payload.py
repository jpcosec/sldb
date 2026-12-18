"""One tracked document's runtime record and payload addressing, api-side.

``runtime_document`` narrows ``load_runtime_documents`` to one document by name,
path, ``Model/name`` or ``Model:name``, optionally behind ``alias:`` for a linked store; it is the one
resolver the CLI's ``resolve_runtime_doc`` and the serve routes share. ``leaf_paths`` names every
addressable field of a payload with the dotted paths ``deep_get`` reads.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sldb.stores.schema.model_registry.model_reference import resolve_model_ref
from sldb.stores.doc_ref import matches_doc_ref, split_doc_ref
from sldb.stores.store_links import find_link
from sldb.core.exceptions import SLDBDocumentTargetError
from sldb.store.query import load_matching_documents
from sldb.stores.documents.missing_target import refuse_missing


def runtime_document(store_path: Path, pythonpath: str | None, doc_ref: str) -> Any:
    """The RuntimeDocument of one doc; unknown or ambiguous refs raise SLDBDocumentTargetError.

    `alias:ref` reads only the store directly linked under `alias` (see `sldb.stores.doc_ref`);
    a bare ref reads only the local store. The load is tolerant (`accepted_only`): a document
    its model rejects does not abort resolving a sound neighbour, and when the ref names the
    rejected document itself the error names its path and the model's rejection, because no
    runtime document exists for it to resolve to. When the ref names a tracked document whose
    model could not be imported at all, the error names the model, its store and the original
    import failure instead of an unknown target.
    """
    alias, ref = split_doc_ref(store_path, doc_ref)
    docs, invalid, unresolved, scoped = _scoped_documents(store_path, alias, pythonpath, lambda n, p, m: matches_doc_ref(ref, n, p, m))
    candidates = [doc for doc in docs if matches_doc_ref(ref, doc.name, doc.path, doc.model_name)]
    if not candidates:
        refuse_missing(store_path, alias, ref, doc_ref, invalid, unresolved, scoped)
    if len(candidates) > 1:
        export_ids = [f"{doc.model_name}:{doc.name}" for doc in candidates]
        raise SLDBDocumentTargetError(f"Ambiguous document target '{doc_ref}' (candidates: {', '.join(export_ids)}). Use 'Model/DocName', 'Model:DocName' or a tracked path.", export_ids)
    return candidates[0]


def _scope(store_path: Path, alias: str | None) -> tuple[Path, str]:
    """`(store, name)` a ref reads: the local store, or the store linked under `alias`."""
    if alias is None:
        return store_path, "local"
    link = find_link(store_path, alias)
    if link["status"] != "ok":
        raise SLDBDocumentTargetError(f"Linked store '{alias}' is {link['status']}: {link['resolved']}")
    return Path(link["resolved"]), alias


def _scoped_documents(store_path: Path, alias: str | None, pythonpath: str | None, keep) -> tuple[list[Any], list[tuple[str, str, str, str]], list, Path]:
    """The sound documents of the scoped store that `keep` (index name, path, model) accepts, each rejected one as (path, model, message,
    store), each model that did not resolve as `load_runtime_documents` reports it, and the
    scoped store path itself."""
    scoped, store_name = _scope(store_path, alias)
    rejected: list[tuple[str, str, str, str]] = []
    unresolved: list = []
    docs = load_matching_documents(scoped, resolve_model_ref, pythonpath, keep, store_name=store_name, rejected=rejected, unresolved=unresolved)
    return docs, rejected, unresolved, scoped


