"""Write the empty indexes of a new store and register it in the global catalog.

Moved here from `sldb.cli.commands.store_init`.
"""

from __future__ import annotations

from pathlib import Path

from sldb.store.catalog import register_project_store
from sldb.store.hashing import hash_models_layer
from sldb.store.io import index_db, save_semantic_dag, save_semantic_index, save_store_index
from sldb.store.models import SemanticDAG, SemanticIndex, StoreIndex
from sldb.store.predicates import default_predicates
from sldb.store.resolver import global_store_path


def write_empty_store(store_path: Path, built: bool = True) -> None:
    """Write a store index seeded with the default predicates, an empty DAG and semantic index.

    The root hash is sealed over the empty model layer, so a new store (or one that only
    links others) passes `stores check` without a `stores update`.

    Args:
        store_path: The `.sldb` directory to create.
        built: Whether the index counts as built afterwards (False: a build is about to fill it).
    """
    store_path.mkdir(parents=True, exist_ok=True)
    index_db.drop_store(store_path)  # rows a deleted store of the same name left in the cache
    save_store_index(store_path, StoreIndex(predicates=default_predicates(), store_hash=hash_models_layer([])))
    save_semantic_dag(store_path, SemanticDAG(equivalences={}))
    save_semantic_index(store_path, SemanticIndex())
    if built:  # a new store is complete as it is; a build from sources marks it when it ends
        index_db.mark_built(store_path)


def register_in_global_catalog(store_path: Path) -> None:
    """Record a project store in the global store, creating the global store when missing.

    Only stores under HOME are recorded (see `register_project_store`); the global store
    itself is never registered in itself.

    Args:
        store_path: The project's `.sldb` directory.
    """
    global_store = global_store_path().resolve()
    if store_path.resolve() == global_store:
        return
    if not global_store.exists():
        write_empty_store(global_store)
    register_project_store(store_path)
