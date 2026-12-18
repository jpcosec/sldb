from __future__ import annotations

from functools import partial
from pathlib import Path

from sldb.store.exceptions import SLDBModelError
from sldb.store.query_engine.accepted_load import load_accepted
from sldb.store.codec import StoreCodec, default_codec
from sldb.store.layout import project_root
from sldb.store.io import (
    load_documents_index,
    load_models_index,
    load_store_index,
)
from sldb.store.query_engine.models import RuntimeDocument
from sldb.store.source_read import guarded_text
from sldb.store.federated_documents import linked_stores, load_federated_documents as _load_federated_documents
from sldb.store.model_resolution import resolve_model_type as _resolve_model_type
from sldb.store.runtime_cache import cached_document, cached_store, invalidate_runtime_cache


_linked_stores = linked_stores  # nombre privado con el que api y tests lo importaban


def _resolve_path(base: Path, maybe_relative: str) -> Path:
    """Resolves a potentially relative path against a base path."""
    path = Path(maybe_relative)
    return path if path.is_absolute() else (base / path).resolve()


def _extract_doc(doc, root, model_type, m_entry, s_name, s_path, codec: StoreCodec) -> RuntimeDocument | None:
    if (text := guarded_text(root, root / doc.path)) is None:
        return None  # missing, or not read (source_read): `stores check` names it
    return RuntimeDocument(store_name=s_name, store_path=s_path, model_name=m_entry.name, model_type=model_type, name=doc.name, path=doc.path, payload=codec.extract(model_type, text), semantic_tags=list(doc.semantic_tags), source_hash=doc.source_hash, content_hash=doc.content_hash, field_hashes=dict(doc.field_hashes or {}), provenance=doc.provenance)


def _load_doc(doc, root, model_type, m_entry, s_name, s_path, codec: StoreCodec = default_codec) -> RuntimeDocument | None:
    """One document, from the per-document cache when the default codec is in use."""
    if codec is not default_codec:
        return _extract_doc(doc, root, model_type, m_entry, s_name, s_path, codec)
    return cached_document(doc, root, s_path, s_name, m_entry.name, model_type, lambda: _extract_doc(doc, root, model_type, m_entry, s_name, s_path, codec))


def _note_unresolved(unresolved, m, s_name: str, s_path: Path, errors: list) -> None:
    if unresolved is not None:
        # A resolver declining with None (model_type_of) appends no exception: name that reason.
        reason = errors[-1] if errors else SLDBModelError(f"model {m.model_ref!r} did not resolve: the resolver returned None without raising an exception")
        unresolved.append((m.name, m.model_ref, s_name, str(s_path), reason))


def _load_one(s_path: Path, s_name: str, resolver, p_path, codec: StoreCodec = default_codec, accepted_only: bool = False, rejected: list[tuple[str, str, str, str]] | None = None, unresolved: list | None = None, keep=None) -> list[RuntimeDocument]:
    root, docs = project_root(s_path), []
    load = partial(load_accepted, _load_doc, rejected=rejected) if accepted_only else _load_doc
    for m in load_store_index(s_path).models:
        m_type = _resolve_model_type(resolver, m.model_ref, p_path, root, errors := [])
        if m_type is None:
            _note_unresolved(unresolved, m, s_name, s_path, errors)
            continue
        entries = _entries(root / load_models_index(root / m.models_index).documents_index, m.name, keep)
        docs.extend([d for doc in entries if (d := load(doc, root, m_type, m, s_name, s_path, codec))])
    return docs


def _entries(docs_path: Path, model_name: str, keep) -> list:
    """The model's index entries, or only those `keep(name, path, model)` accepts (copied alone)."""
    if keep is None:
        return load_documents_index(docs_path).documents
    from sldb.store.io.documents_index import DocumentsIndexIO
    return DocumentsIndexIO.load_kept(docs_path, lambda name, path: keep(name, path, model_name)).documents


def _load_store_docs(s_path: Path, s_name: str, resolver, p_path, codec, accepted_only, rejected, unresolved) -> list[RuntimeDocument]:
    mine: list = []
    loader = lambda: _load_one(s_path, s_name, resolver, p_path, codec, accepted_only, rejected, mine)  # noqa: E731
    try:
        docs = cached_store(s_path, s_name, p_path, loader) if codec is default_codec and not accepted_only else loader()
    finally:
        if unresolved is not None: unresolved.extend(mine)
    if mine and codec is default_codec and not accepted_only: invalidate_runtime_cache(s_path)
    return docs


def load_runtime_documents(store_path: Path, resolve_model_ref, pythonpath: str | None = None, include_linked: bool = False, codec: StoreCodec = default_codec, store_name: str = "local", accepted_only: bool = False, rejected: list[tuple[str, str, str, str]] | None = None, unresolved: list | None = None) -> list[RuntimeDocument]:
    """The store's tracked documents, extracted; cached by their files' state under the default
    codec (the list is fresh per call, the documents shared). `store_name` is the alias a linked
    store read alone carries. `accepted_only` (uncached, as `stores check`) leaves out documents
    their model rejects, adding each to `rejected` as (path, model, message, store) when given; models
    that do not resolve are added to `unresolved` when given as (model, model_ref, store name,
    store path, original exception), and a partial load is not left cached."""
    def one(path: Path, name: str) -> list[RuntimeDocument]:
        return _load_store_docs(path, name, resolve_model_ref, pythonpath, codec, accepted_only, rejected, unresolved)

    return _load_federated_documents(store_path, one) if include_linked else list(one(store_path, store_name))



def load_matching_documents(store_path: Path, resolver, pythonpath: str | None, keep, *, store_name: str = "local", rejected: list | None = None, unresolved: list | None = None) -> list[RuntimeDocument]:
    """The accepted documents whose index entry `keep(name, path, model)` accepts, extracting only
    those: resolving one document must not extract the whole store (a walk over it is quadratic)."""
    return _load_one(store_path, store_name, resolver, pythonpath, accepted_only=True, rejected=rejected, unresolved=unresolved, keep=keep)

from sldb.store.query_engine.structural import (  # noqa: E402
    list_structural as list_structural,
    get_structural as get_structural,
)
from sldb.store.query_engine.structural_queries import (  # noqa: E402
    glob_structural as glob_structural,
    find_structural as find_structural,
)
from sldb.store.query_engine.semantic import (  # noqa: E402
    list_semantic as list_semantic,
    get_semantic as get_semantic,
    glob_semantic as glob_semantic,
    find_semantic as find_semantic,
)
from sldb.store.query_engine.global_semantic import (  # noqa: E402
    get_global_semantic as get_global_semantic,
    list_global_semantic as list_global_semantic,
)
