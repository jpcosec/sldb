"""Setting a store's predicates to the declared ones plus sldb's own (`stores build`)."""

from __future__ import annotations

from pathlib import Path

from sldb.api.stores.store_declaration import StoreDeclaration
from sldb.store.io import load_store_index, save_store_index
from sldb.store.models import PredicateEntry


def _own_predicates() -> set[str]:
    """sldb's own predicate names: `init`'s defaults and one per builtin relation type."""
    from sldb.models.builtin_relation_types import BUILTIN_RELATION_TYPES
    from sldb.store.predicates import default_predicates

    return {entry.name for entry in default_predicates()} | {spec["name"] for spec in BUILTIN_RELATION_TYPES}


def apply_predicates(store_path: Path, declaration: StoreDeclaration) -> bool:
    """Set the store's predicates to the declared ones plus sldb's own; True when they changed.

    sldb's own predicates (``init``'s defaults and one per builtin relation type) are not
    declared: a declaration that names none of them keeps them as the store has them, and one
    that names one of them sets it as declared.
    """
    index = load_store_index(store_path)
    own = _own_predicates()
    declared = [PredicateEntry(name=n, axis=v["axis"], description=v.get("description", "")) for n, v in declaration.predicates.items()]
    wanted = [entry for entry in index.predicates if entry.name in own and entry.name not in declaration.predicates] + declared
    if sorted(index.predicates, key=lambda p: p.name) == sorted(wanted, key=lambda p: p.name):
        return False
    save_store_index(store_path, index.model_copy(update={"predicates": wanted}))
    return True
