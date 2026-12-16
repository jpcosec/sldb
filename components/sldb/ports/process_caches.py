"""The registry of sldb's process caches: every long-lived in-memory cache declares
itself here when it is created, so `forget_process_caches` can empty all of them (or
only one store's entries) from `sldb.api` instead of each cache growing until the
process dies. Living in `ports`, the lowest layer, any cache above can register."""

from __future__ import annotations

from collections.abc import Callable, Mapping, MutableMapping, MutableSet
from pathlib import Path
from typing import Any

_Entry = tuple[Callable[[], Any], Callable[[str], int] | None, bool, bool, Any]
_REGISTRY: dict[str, _Entry] = {}


def _clear_for(target: Any) -> Callable[[], Any]:
    if hasattr(target, "cache_clear"):
        return target.cache_clear
    if hasattr(target, "clear"):
        return target.clear
    if callable(target):
        return target
    raise TypeError(f"not a process cache: {target!r}")


def register_process_cache(name: str, target: Any, *, forget_store: Callable[[str], int] | None = None, clear_all_for_store: bool = False, by_project_root: bool = False) -> Any:
    """Declare `target` (a mapping/set, an `lru_cache` function or a clear callable) as a process cache."""
    _REGISTRY[name] = (_clear_for(target), forget_store, clear_all_for_store, by_project_root, target)
    return target


def process_cache_names() -> tuple[str, ...]:
    """The names of every cache declared in this process, sorted."""
    return tuple(sorted(_REGISTRY))


def forget_process_caches(store: str | Path | None = None) -> int:
    """Empty every registered cache, or only the entries belonging to `store`.

    Returns how many entries were dropped (a cache that can only be cleared
    whole counts as one). Entries are recomputable, so the next read rebuilds them.
    This is what to call after writing a store outside the API: the caches that
    carry their own invalidation (documents hash, index, shards, runtime) run
    it here, so the next read sees the outside write without reopening anything.
    """
    candidates = _store_strings(store) if store is not None else None
    return sum(_forget_one(entry, candidates) for entry in list(_REGISTRY.values()))


def _forget_one(entry: _Entry, candidates: tuple[str, ...] | None) -> int:
    clear, forget_store, clear_all, by_root, target = entry
    if candidates is None:
        return _count(target, clear)
    if by_root:
        return _drop_matching(target, (str(Path(candidates[0]).parent),))
    if forget_store is not None:
        return forget_store(candidates[0])
    if clear_all or hasattr(target, "cache_clear") or callable(target) and not _is_container(target):
        return _count(target, clear)
    return _drop_matching(target, candidates)


def _count(target: Any, clear: Callable[[], Any]) -> int:
    known = len(target) if _is_container(target) else 1
    clear()
    return known


def _is_container(target: Any) -> bool:
    return isinstance(target, (MutableMapping, MutableSet))


def _store_strings(store: str | Path) -> tuple[str, ...]:
    raw = str(store)
    resolved = str(Path(store).expanduser().resolve())
    names = (resolved, raw) if resolved != raw else (raw,)
    return names


def _drop_matching(target: Any, candidates: tuple[str, ...]) -> int:
    if not _is_container(target):
        return 0
    items = list(target) if isinstance(target, MutableSet) else list(target.keys())
    drop = [item for item in items if _mentions(item, candidates)]
    for item in drop:
        target.pop(item, None) if isinstance(target, MutableMapping) else target.discard(item)
    return len(drop)


def _mentions(value: Any, candidates: tuple[str, ...]) -> bool:
    if isinstance(value, (str, Path)):
        text = str(value)
        return any(text == name or text.startswith(name.rstrip("/") + "/") for name in candidates)
    if isinstance(value, Mapping):
        return any(_mentions(k, candidates) or _mentions(v, candidates) for k, v in value.items())
    if isinstance(value, (tuple, list, set, frozenset)):
        return any(_mentions(piece, candidates) for piece in value)
    return False
