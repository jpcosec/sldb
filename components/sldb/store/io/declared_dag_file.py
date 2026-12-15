"""The versioned declared-DAG file (`<store>/semantic_dag.yaml`): read (once per file
state), migrated from where a store kept its declarations before, merged over the
derived DAG, and written back from its hand-written part. See `semantic_dag`.
"""

from __future__ import annotations

from pathlib import Path

from sldb.store.io.semantic_dag_declared import data_of, hand_from_data, hand_of, merge_declared, union_dags
from sldb.store.io.utils import StoreIOUtils, yaml_dump, yaml_load
from sldb.store.layout import declared_semantic_dag_path, semantic_dag_path
from sldb.store.models import SemanticDAG
from sldb.ports.process_caches import register_process_cache
from sldb.ports.bounded_cache import BoundedCache

_READ = register_process_cache("store.io.declared_dag_file._READ", BoundedCache(max_entries=64))


def state_of(path: Path) -> tuple[int, int, int] | None:
    """`(ino, mtime_ns, size)` of `path`, or None when it cannot be stat'ed."""
    try:
        st = path.stat()
    except OSError:
        return None
    return (st.st_ino, st.st_mtime_ns, st.st_size)


def merged_with_declared(store_path: Path, dag: SemanticDAG) -> SemanticDAG:
    """`dag` with the versioned declarations merged over it."""
    declared = declared_of(store_path, dag)
    merge_declared(dag, declared)
    return dag


def sync_declared(store_path: Path, dag: SemanticDAG) -> None:
    """Rewrite the versioned file from `dag`'s hand-written part; delete it when none is left."""
    declared = hand_of(dag)
    path = declared_semantic_dag_path(store_path)
    if not declared.nodes and not declared.equivalences:
        if path.is_file():
            path.unlink()
            _READ.pop(str(path), None)
        return
    if read_declared(store_path) == declared:
        return
    write_declared(store_path, declared)


def declared_of(store_path: Path, dag: SemanticDAG) -> SemanticDAG:
    """The versioned declarations; else the one-time migration from before the file."""
    declared = read_declared(store_path)
    return declared if declared is not None else migrate_once(store_path, dag)


def read_declared(store_path: Path) -> SemanticDAG | None:
    """The declared file's hand-written part, parsed once per file state; None when absent."""
    path = declared_semantic_dag_path(store_path)
    state = state_of(path)
    if state is None:
        return None
    hit = _READ.get(str(path))
    if hit is None or hit[0] != state:
        hit = _READ[str(path)] = (state, _parse_file(path))
    return hit[1]


def _parse_file(path: Path) -> SemanticDAG:
    """The declared file's hand-written part; an unreadable file declares nothing."""
    try:
        return hand_from_data(yaml_load(path.read_text(encoding="utf-8")))
    except Exception:
        return SemanticDAG()


def migrate_once(store_path: Path, dag: SemanticDAG) -> SemanticDAG:
    """The declarations a store kept before the versioned file, written to it once."""
    declared = union_dags(_legacy_declared(store_path), hand_of(dag))
    _write_if_any(store_path, declared)
    return declared


def _legacy_declared(store_path: Path) -> SemanticDAG:
    """What the cache file (`semantic_dag_path`) still holds, or nothing."""
    cache_file = semantic_dag_path(store_path)
    if not cache_file.is_file():
        return SemanticDAG()
    return _parse_file(cache_file)


def _write_if_any(store_path: Path, declared: SemanticDAG) -> None:
    """Write `declared` when there is any and the store is writable."""
    if (declared.nodes or declared.equivalences) and store_path.is_dir():
        try:
            write_declared(store_path, declared)
        except OSError:
            pass  # a store read from a read-only place still gets its declarations merged


def write_declared(store_path: Path, declared: SemanticDAG) -> None:
    """Write `declared` to the versioned file, and keep it as the cached read."""
    path = declared_semantic_dag_path(store_path)
    StoreIOUtils._atomic_write(path, yaml_dump(data_of(declared)))
    state = state_of(path)
    if state is not None:
        _READ[str(path)] = (state, SemanticDAG.model_validate(declared.model_dump()))
