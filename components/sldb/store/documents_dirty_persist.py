"""The dirty-document sets of `documents_dirty`, kept in the SQLite index
(`documents_dirty_store`) sealed with the index's identity+generation, so an incremental
update in a new process processes only what changed. No loose `documents_dirty.json` any
more. Saving does not move the generation (no `next_rev`): the seal is fixed at save time
and the next index write invalidates it, exactly as the signed file did. A missing, corrupt
or stale seal reads as "no baseline" and the caller compares every document, silently."""

from __future__ import annotations

import json
from pathlib import Path

from sldb.store import documents_dirty_store as store
from sldb.store.io import index_db

Key = tuple[str, str, str]
Stored = store.Stored
snapshot = store.snapshot
restore = store.restore
delete = store.delete


def _signature(s_path: Path) -> str | None:
    """The SQLite index's identity and generation."""
    try:
        return json.dumps([index_db.identity(s_path), index_db.generation(s_path)])
    except Exception:
        return None


def load(s_path: Path) -> dict[Key, set[str]]:
    """What the index holds for this store; {} when absent, corrupt or under another signature."""
    try:
        signature, docs, namespaces = store.stored(s_path)
    except Exception:
        return {}
    if signature is None or signature != _signature(s_path):
        delete(s_path)
        return {}
    return _grouped(s_path, docs, namespaces)


def _grouped(s_path: Path, docs: list, namespaces: list) -> dict[Key, set[str]]:
    """The stored rows as dirty sets, every known namespace present even when empty."""
    loaded: dict[Key, set[str]] = {(str(s_path), m, ns): set() for m, ns in namespaces}
    for model, namespace, name in docs:
        loaded.setdefault((str(s_path), model, namespace), set()).add(name)
    return loaded


def save(s_path: Path, dirty: dict[Key, set[str]]) -> None:
    """Rewrite the tables with every entry this process holds for the store; silent on failure."""
    try:
        signature = _signature(s_path)
        if signature is None or not s_path.exists():
            return
        mine = [(m, ns, v) for (p, m, ns), v in sorted(dirty.items()) if p == str(s_path)]
        docs = [(m, ns, n) for m, ns, v in mine for n in sorted(v)]
        store.replace(s_path, (signature, docs, [(m, ns) for m, ns, _ in mine]))
    except Exception:
        pass
