"""Derived results per model, keyed by the model's place in the hash chain: model_hash covers
the model's documents and its contract, so a model whose key is unchanged is not
walked again by a rebuild. In memory and on disk under the user's cache dir
(sldb.store.user_cache), so a new process skips the same models. Derived; safe to delete."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from sldb.store import user_cache
from sldb.ports.process_caches import register_process_cache
from sldb.ports.bounded_cache import BoundedCache

_MEM = register_process_cache("store.built_cache._MEM", BoundedCache(max_entries=8))
_IDENTITY = "_index_identity"


def _file(s_path: Path) -> Path | None:
    return user_cache.built_cache_file(s_path)


def _all(s_path: Path) -> dict:
    """The entries derived from the store's current index: none when the index was built
    again since (its `identity` moved), as its rows are what these entries stand for."""
    from sldb.store.io import index_db

    key, identity = str(s_path), index_db.identity(s_path)
    if _MEM.get(key, {}).get(_IDENTITY) != identity:
        loaded = _load(s_path)
        _MEM[key] = loaded if loaded.get(_IDENTITY) == identity else {_IDENTITY: identity}
    return _MEM[key]


def _load(s_path: Path) -> dict:
    try:
        path = _file(s_path)
        return json.loads(path.read_text(encoding="utf-8")) if path else {}
    except (OSError, ValueError):
        return {}


def model_key(m_idx: Any) -> str:
    """model_hash plus what the models index records about the class: version and semantics.

    The node, not the roster: a derived result built under one contract must not be reused
    under another, and the contract is exactly what the roster alone cannot see.
    """
    return f"{m_idx.model_hash}|{m_idx.version}|{','.join(m_idx.semantics or [])}"


def get(s_path: Path, kind: str, model: str, key: str) -> Any:
    entry = _all(s_path).get(kind, {}).get(model)
    return entry["value"] if entry is not None and entry.get("key") == key else None


def get_stale(s_path: Path, kind: str, model: str) -> Any:
    """The last value cached for `model`, regardless of whether its key still matches: a
    rebuild whose key moved (a source_hash change moved the model's roster_hash) still finds
    here the per-document work it does not need to redo (PLAN 15 M2)."""
    entry = _all(s_path).get(kind, {}).get(model)
    return entry["value"] if entry is not None else None


def put(s_path: Path, kind: str, model: str, key: str, value: Any) -> None:
    _all(s_path).setdefault(kind, {})[model] = {"key": key, "value": value}
    try:
        path = _file(s_path)
        if path is None:
            return
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(_all(s_path), ensure_ascii=False), encoding="utf-8")
    except (OSError, TypeError, ValueError):
        pass


def clear() -> None:
    _MEM.clear()
