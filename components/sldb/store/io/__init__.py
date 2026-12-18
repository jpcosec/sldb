from pathlib import Path
from sldb.store.io.lock import StoreIOLock
from sldb.store.io.store_index import StoreIndexIO
from sldb.store.io.models_index import ModelsIndexIO
from sldb.store.io.documents_index import DocumentsIndexIO
from sldb.store.io.sections_index import SectionsIndexIO
from sldb.store.io.semantic_dag import SemanticDAGIO
from sldb.store.io.semantic_index import SemanticIndexIO
from sldb.store.models import DocumentsIndex, ModelsIndex, SectionsIndex, SemanticDAG, SemanticIndex, StoreIndex
from sldb.ports.process_caches import register_process_cache
from sldb.ports.bounded_cache import BoundedCache

def store_lock(store_path: Path, wait: bool = False):
    return StoreIOLock(store_path).acquire(wait)

# -- index cache ---------------------------------------------------------------------------
#
# The store index, each model's index and the semantic DAG are single records of the SQLite
# index (`sldb.store.io.index_db`), read by every query and every operation many times per call
# chain. Each parsed record is kept keyed by its path and the rev its row carries, and returned
# as a copy so a caller that mutates and saves it never changes the cached object.

from sldb.store.io import index_db
from sldb.store.layout import semantic_dag_path as _semantic_dag_path, store_index_path as _store_index_path

_INDEXES = register_process_cache("store.io._INDEXES", BoundedCache(max_entries=512))


def _fast_copy(index):
    """An independent copy of a parsed index, cheaper than `model_copy(deep=True)`: pydantic's
    own dump/validate round-trip instead of the generic recursive `copy.deepcopy` it uses
    internally (PLAN 15 M2)."""
    return type(index).model_validate(index.model_dump())


def _load_record(path: Path, model_type, missing, copy: bool = True):
    """The record's cached copy while its row keeps its rev (one indexed lookup, no JSON).
    `copy=False`: the cached instance itself, for a caller that only reads it."""
    key, hit = index_db.key_of(path), _INDEXES.get(str(path))
    rev = index_db.rev_of(key) if key is not None else None
    if rev is not None and hit is not None and hit[0] == rev:
        return _fast_copy(hit[1]) if copy else hit[1]
    found = index_db.read(key) if rev is not None else None
    if found is None:
        return _legacy_record(path, missing, copy)
    hit = _INDEXES[str(path)] = (found[0], model_type(**found[1]))
    return _fast_copy(hit[1]) if copy else hit[1]


def _legacy_record(path: Path, missing, copy: bool = True):
    """A record of a store with no SQLite index (a linked store not opened by this sldb yet):
    its old YAML, parsed once per file state, since a store's every query reads its root."""
    try:
        st = path.stat()
        sig = -(st.st_mtime_ns ^ st.st_size) - 1  # negative: never a row's rev
    except OSError:
        sig = -1
    hit = _INDEXES.get(str(path))
    if hit is None or hit[0] != sig:
        hit = _INDEXES[str(path)] = (sig, missing())
    return _fast_copy(hit[1]) if copy else hit[1]


def _save_record(path: Path, index) -> None:
    """Write only when the content differs from what the record already holds: a rebuild that
    changes nothing leaves the row, its rev and every cache keyed on it alone."""
    key = index_db.key_of(path)
    if key is None:
        raise ValueError(f"{path} names no index record")
    hit = _INDEXES.get(str(path))
    if hit is not None and hit[1] == index and index_db.rev_of(key) == hit[0]:
        return
    rev = index_db.write(key, index.model_dump())
    _INDEXES[str(path)] = (rev, _fast_copy(index))


def invalidate_index_cache() -> None:
    _INDEXES.clear()


register_process_cache("store.io.invalidate_index_cache", invalidate_index_cache, forget_store=lambda _store: (invalidate_index_cache(), 1)[1])


#: Builds the SQLite index of a store that has none, `(store_path) -> bool` (True when it built
#: one). Registered by the operations layer (`sldb.stores.index_build`), which owns the build:
#: a linked store read before any open of its own (a fresh clone, where `.sldb/core` is not in
#: git) gets its index from its sources instead of falling back to the YAML it no longer has.
BUILD_MISSING_INDEX: list = []


def _missing_store_index(store_path: Path) -> StoreIndex:
    # Read again even when no builder built it here: another process may have just built it.
    any(build(store_path) for build in BUILD_MISSING_INDEX)
    key = index_db.key_of(_store_index_path(store_path))
    found = index_db.read(key) if key is not None else None
    return StoreIndex(**found[1]) if found is not None else StoreIndexIO.load(store_path)


def load_store_index(store_path: Path, copy: bool = True) -> StoreIndex:
    """The store's index; `copy=False`: the cached instance, read-only (a caller that edits it must copy)."""
    return _load_record(_store_index_path(store_path), StoreIndex, lambda: _missing_store_index(store_path), copy)

def save_store_index(store_path: Path, index: StoreIndex) -> None:
    _save_record(_store_index_path(store_path), index)

def load_models_index(path: Path) -> ModelsIndex:
    return _load_record(path, ModelsIndex, lambda: ModelsIndexIO.load(path))

def save_models_index(path: Path, index: ModelsIndex) -> None:
    _save_record(path, index)

def load_documents_index(path: Path) -> DocumentsIndex:
    # PLAN 15 capa 7: composed from per-document shards, not one file at `path` (which may not
    # exist at all once sharded) — see load_sections_index for why the (path, mtime/size)
    # cache above cannot be reused here.
    return DocumentsIndexIO.load(path)

def save_documents_index(path: Path, index: DocumentsIndex) -> None:
    DocumentsIndexIO.save(path, index)

def load_sections_index(path: Path) -> SectionsIndex:
    # PLAN 15 capa 5: composed from per-document shards, not one file at `path` (which may not
    # exist at all once sharded) — the (path, mtime/size) cache above would freeze on its first
    # ever call for this path (signature (0, 0), forever, once there is no file there). Shards
    # already cache themselves, per shard, in sldb.store.io.shards.
    return SectionsIndexIO.load(path)

def save_sections_index(path: Path, index: SectionsIndex) -> None:
    SectionsIndexIO.save(path, index)

def load_semantic_dag(store_path: Path) -> SemanticDAG:
    # over the derived DAG, the hand-written declarations of the versioned `semantic_dag.yaml`
    return SemanticDAGIO.with_declared(store_path, _load_record(_semantic_dag_path(store_path), SemanticDAG, lambda: SemanticDAGIO.load(store_path)))

def save_semantic_dag(store_path: Path, dag: SemanticDAG) -> None:
    _save_record(_semantic_dag_path(store_path), dag)
    if dag.nodes or dag.equivalences:  # an empty DAG is a new store's skeleton: it must not
        SemanticDAGIO.sync_declared(store_path, dag)  # erase declarations a rebuild keeps

def load_semantic_index(store_path: Path) -> SemanticIndex:
    # PLAN 15 capa 5: composed from per-document shards, not the one (now legacy) file this
    # cache is keyed on — see load_sections_index for why that cache cannot be reused here.
    return SemanticIndexIO.load(store_path)

def save_semantic_index(store_path: Path, index: SemanticIndex) -> None:
    SemanticIndexIO.save(store_path, index)
