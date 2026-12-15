"""Cached reading of the `tag_namespaces`/`tag_models` declaration for the built-in
tag family: `load_declaration` revalidates the whole declaration on each call."""

from __future__ import annotations

from pathlib import Path

from sldb.stores.store_declaration import declaration_path, load_declaration
from sldb.stores.tag_namespace import TagNamespace
from sldb.ports.process_caches import register_process_cache
from sldb.ports.bounded_cache import BoundedCache

_DECLARED = register_process_cache("stores.rules.builtin_tag_declaration._DECLARED", BoundedCache(max_entries=64))


def declared_tag_data(store_path: Path) -> tuple[dict[str, TagNamespace], set[str]]:
    """`(tag namespaces, tag models)` of the declaration, validated once per file state."""
    path = declaration_path(store_path)
    state = _state_of(path)
    if state is None:
        return {}, set()
    hit = _DECLARED.get(str(path))
    if hit is None or hit[0] != state:
        hit = _DECLARED[str(path)] = _entry(store_path, state)
    return hit[1], hit[2]


def _state_of(path: Path) -> tuple[int, int, int] | None:
    try:
        st = path.stat()
    except OSError:
        return None
    return (st.st_ino, st.st_mtime_ns, st.st_size)


def _entry(store_path: Path, state: tuple[int, int, int]) -> tuple[tuple[int, int, int], dict[str, TagNamespace], set[str]]:
    declaration = load_declaration(store_path)
    return (state, {ns.name: ns for ns in declaration.tag_namespaces}, set(declaration.tag_models))
