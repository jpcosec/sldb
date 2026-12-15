"""The file states a read verified unchanged, kept outside the store in `.sldb_cache/file_states.json`.

The stat a document's text was last hashed at when that stat is newer than the index's:
a fresh clone keeps the content and moves every mtime, so the index row is stale by
stat alone. Recording the verified stat here (keyed by the `source_hash` it was
verified against, so a reindexed document never trusts another document's entry) lets
the next read skip rehashing without writing to `.sldb/`. Missing or corrupt reads as
empty: every such document is hashed again, as if the cache had never been written.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any, Iterable

from sldb.store.layout import cache_dir

FILE_STATES_CACHE_NAME = "file_states.json"


def cached_file_states(store_path: Path) -> dict[tuple[str, str], tuple[int, int, str]]:
    """{(model, name): (mtime_ns, size, source_hash)} a read verified unchanged."""
    return _parse_entries(_read_entries(store_path))


def _read_entries(store_path: Path) -> Any:
    """The cache file's `entries`, or {} when missing or corrupt."""
    try:
        data = json.loads((cache_dir(store_path) / FILE_STATES_CACHE_NAME).read_text(encoding="utf-8"))
        return data["entries"]
    except (OSError, ValueError, KeyError, TypeError):
        return {}


def _parse_entries(entries: Any) -> dict[tuple[str, str], tuple[int, int, str]]:
    """`{(model, name): (mtime_ns, size, source_hash)}` of the well-formed entries."""
    if not isinstance(entries, dict):
        return {}
    out: dict[tuple[str, str], tuple[int, int, str]] = {}
    for key, value in entries.items():
        parsed = _parse_entry(key, value)
        if parsed is not None:
            out[parsed[0]] = parsed[1]
    return out


def _parse_entry(key: Any, value: Any) -> tuple[tuple[str, str], tuple[int, int, str]] | None:
    """One `entries` item as `((model, name), (mtime_ns, size, source_hash))`, or None when malformed."""
    try:
        model, name = str(key).split("/", 1)
        mtime_ns, size, source_hash = value
        return (model, name), (int(mtime_ns), int(size), str(source_hash))
    except (ValueError, TypeError):
        return None


def record_cached_file_states(store_path: Path, states: Iterable[tuple[str, str, int, int, str]]) -> None:
    """Merge (model, name, mtime_ns, size, source_hash) into the `.sldb_cache` file-states
    cache, atomically (tmp + `os.replace`). Best effort: a read that cannot keep its
    verified stats simply rehashes next time, so any failure is silent."""
    try:
        entries = _merged_entries(store_path, states)
        _write_entries(cache_dir(store_path) / FILE_STATES_CACHE_NAME, entries)
    except OSError:
        pass


def _merged_entries(store_path: Path, states: Iterable[tuple[str, str, int, int, str]]) -> dict:
    """The cached states with `states` merged over them, by `"model/name"` key."""
    entries = {f"{model}/{name}": [mtime_ns, size, source_hash]
               for (model, name), (mtime_ns, size, source_hash) in cached_file_states(store_path).items()}
    entries.update({f"{model}/{name}": [mtime_ns, size, source_hash] for model, name, mtime_ns, size, source_hash in states})
    return entries


def _write_entries(path: Path, entries: dict) -> None:
    """Write `entries` to the cache file atomically (tmp + `os.replace`)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f"{FILE_STATES_CACHE_NAME}.{os.getpid()}.tmp")
    tmp.write_text(json.dumps({"version": 1, "entries": entries}, sort_keys=True), encoding="utf-8")
    os.replace(tmp, path)
