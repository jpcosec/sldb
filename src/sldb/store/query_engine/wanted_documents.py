"""The runtime load of only the wanted documents: grouped by store and model, each read
through its own shard and the per-document cache, so the cost is proportional to what was
asked for, never to the store (no other model's roster is composed, no unwated document is
extracted). Tolerant like `accepted_only`: a document its model rejects, one that does not
load, and a model that does not resolve are left out."""

from __future__ import annotations

from pathlib import Path

from pydantic import ValidationError

from sldb.store.codec import default_codec
from sldb.store.io import load_store_index
from sldb.store.io.shards import load_document_shard
from sldb.store.layout import documents_shard_path, project_root, store_exists
from sldb.store.federated_documents import linked_stores as _linked_stores
from sldb.store.model_resolution import resolve_model_type as _resolve_model_type
from sldb.store.query import _load_doc
from sldb.store.query_engine.models import RuntimeDocument
from sldb.store.source_read import guarded_text


def load_runtime_documents_for(store_path: Path, resolver, wanted, include_linked: bool = False) -> list[RuntimeDocument]:
    """Only `wanted` (`(store_name, model_name, name, path)`; store_name `local` or a link
    alias, path relative to that store's project root), extracted."""
    stores = _federated_stores(store_path, include_linked)
    docs: list[RuntimeDocument] = []
    for key, by_name in _groups(wanted).items():
        docs.extend(_load_group(stores, resolver, key, by_name))
    return docs


def _groups(wanted) -> dict[tuple[str, str], dict[str, str]]:
    groups: dict[tuple[str, str], dict[str, str]] = {}
    for s_name, model_name, doc_name, rel_path in wanted:
        groups.setdefault((s_name, model_name), {})[doc_name] = rel_path
    return groups


def _load_group(stores: dict[str, Path], resolver, key: tuple[str, str], by_name: dict[str, str]) -> list[RuntimeDocument]:
    s_name, model_name = key
    s_path = stores.get(s_name)
    entry = None if s_path is None else next((m for m in load_store_index(s_path).models if m.name == model_name), None)
    if entry is None:
        return []
    root = project_root(s_path)
    model_type = _resolve_model_type(resolver, entry.model_ref, None, root)
    if model_type is None:
        return []
    return [doc for name, rel in by_name.items() if (doc := _load_wanted(s_path, s_name, root, entry, model_type, name, rel))]


def _load_wanted(s_path: Path, s_name: str, root: Path, entry, model_type, doc_name: str, rel_path: str) -> RuntimeDocument | None:
    """One wanted document by name (its shard entry, through the per-document cache); when no
    shard entry is indexed, the text at `rel_path` extracted directly."""
    try:
        shard = load_document_shard(documents_shard_path(s_path, entry.name, doc_name))
        if shard is not None:
            return _load_doc(shard, root, model_type, entry, s_name, s_path)
        return _extract_wanted(root, entry, model_type, s_name, s_path, doc_name, rel_path)
    except ValidationError:
        return None


def _extract_wanted(root: Path, entry, model_type, s_name: str, s_path: Path, doc_name: str, rel_path: str) -> RuntimeDocument | None:
    if (text := guarded_text(root, root / rel_path)) is None:
        return None
    return RuntimeDocument(store_name=s_name, store_path=s_path, model_name=entry.name, model_type=model_type, name=doc_name, path=rel_path, payload=default_codec.extract(model_type, text), semantic_tags=[])


def _federated_stores(store_path: Path, include_linked: bool) -> dict[str, Path]:
    """`{store_name: store_path}`: the calling store (`local`) and, when asked, every linked
    store the federated load traverses, each once per canonical path."""
    stores: dict[str, Path] = {"local": store_path.resolve()}
    if include_linked:
        _add_linked(stores, store_path.resolve(), set())
    return stores


def _add_linked(stores: dict[str, Path], current: Path, visited: set[Path]) -> None:
    if current in visited or not store_exists(current):
        return
    visited.add(current)
    for path, alias in _linked_stores(current):
        stores.setdefault(alias, path)
        _add_linked(stores, path, visited)
