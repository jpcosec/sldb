from __future__ import annotations

import os
import sys
from functools import partial
from pathlib import Path

from sldb.store.exceptions import SLDBModelError
from sldb.store.query_engine.accepted_load import load_accepted
from sldb.store.codec import StoreCodec, default_codec
from sldb.store.layout import project_root, store_exists
from sldb.store.io import (
    load_documents_index,
    load_models_index,
    load_store_index,
)
from sldb.store.query_engine.models import RuntimeDocument
from sldb.store.source_read import guarded_text
from sldb.store.runtime_cache import cached_document, cached_store, invalidate_runtime_cache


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


def _expected_module_file(candidate, module_name: str) -> Path | None:
    """Where `module_name` would load from under `candidate` (repo root or its `src/`), if there."""
    parts = module_name.split(".")
    for base in (Path(candidate), Path(candidate) / "src"):
        module_file = base.joinpath(*parts[:-1], f"{parts[-1]}.py")
        if module_file.is_file():
            return module_file.resolve()
        package_file = base.joinpath(*parts, "__init__.py")
        if package_file.is_file():
            return package_file.resolve()
    return None


def _clashing_module(model_ref: str, candidate) -> SLDBModelError | None:
    """`module <m> already imported from <file>` when the module (or its nearest loaded parent)
    already in `sys.modules` comes from a different file than the one under `candidate` would
    load: a second store's same-named package is shadowed by the first import. Detection only;
    the import strategy is unchanged. No module file under `candidate` means no clash to name."""
    if not candidate or ":" not in model_ref:
        return None
    parts = model_ref.split(":", 1)[0].split(".")
    for i in range(len(parts), 0, -1):
        name = ".".join(parts[:i])
        loaded = sys.modules.get(name)
        if loaded is None:
            continue
        file = getattr(loaded, "__file__", None)
        expected = _expected_module_file(candidate, name) if file else None
        if file and expected is not None and Path(file).resolve() != expected:
            return SLDBModelError(f"module {name} already imported from {Path(file).resolve()}")
        return None  # the nearest loaded module is the right one; no clash behind it
    return None


def _resolve_model_type(resolver, model_ref: str, p_path, store_root: Path, errors: list | None = None):
    """Resolve a model from the caller path, then the store's project root (linked stores'
    model_refs resolve relative to their own repo). Append each exception to `errors` when
    given and return None if neither works, so one bad model neither aborts nor vanishes."""
    for candidate in (p_path, str(store_root)):
        try:
            resolved = resolver(model_ref, candidate)
        except Exception as exc:  # noqa: BLE001 - graceful degradation across repos
            if errors is not None: errors.append(_clashing_module(model_ref, candidate) or exc)
            continue
        if resolved is not None:  # a resolver may decline by returning None (model_type_of does)
            return resolved
    return None


def _note_unresolved(unresolved, m, s_name: str, s_path: Path, errors: list) -> None:
    if unresolved is not None:
        # A resolver declining with None (model_type_of) appends no exception: name that reason.
        reason = errors[-1] if errors else SLDBModelError(f"model {m.model_ref!r} did not resolve: the resolver returned None without raising an exception")
        unresolved.append((m.name, m.model_ref, s_name, str(s_path), reason))


def _load_one(s_path: Path, s_name: str, resolver, p_path, codec: StoreCodec = default_codec, accepted_only: bool = False, rejected: list[tuple[str, str, str, str]] | None = None, unresolved: list | None = None) -> list[RuntimeDocument]:
    root, docs = project_root(s_path), []
    load = partial(load_accepted, _load_doc, rejected=rejected) if accepted_only else _load_doc
    for m in load_store_index(s_path).models:
        m_type = _resolve_model_type(resolver, m.model_ref, p_path, root, errors := [])
        if m_type is None:
            _note_unresolved(unresolved, m, s_name, s_path, errors)
            continue
        d_idx = load_documents_index(root / load_models_index(root / m.models_index).documents_index)
        docs.extend([d for doc in d_idx.documents if (d := load(doc, root, m_type, m, s_name, s_path, codec))])
    return docs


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


def _load_federated_documents(store_path: Path, load_one) -> list[RuntimeDocument]:
    """Traverse explicit links once per canonical store, safely across cycles."""
    documents: list[RuntimeDocument] = []
    pending: list[tuple[Path, str]] = [(store_path.resolve(), "local")]
    visited: set[Path] = set()
    while pending:
        _visit_federated_store(pending.pop(0), pending, visited, documents, load_one)
    return documents


def _visit_federated_store(item, pending, visited, documents, load_one) -> None:
    current, name = item
    if current in visited or not store_exists(current):
        return
    visited.add(current)
    documents.extend(load_one(current, name))
    pending.extend(_linked_stores(current))


def _linked_stores(store_path: Path) -> list[tuple[Path, str]]:
    from sldb.store.link_path import resolve_link

    root = project_root(store_path)
    found = [(resolve_link(root, entry.name, entry.path), entry.name) for entry in load_store_index(store_path).stores]
    return [(path, name) for path, name in found if store_exists(path)]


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
