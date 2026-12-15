"""What linking a store refuses: a path that is not a store, the linking store itself, an invalid
or reserved name, or a name already linked."""

from __future__ import annotations

from pathlib import Path
from sldb.api.stores.doc_ref import LINK_NAME, LOCAL
from sldb.core.exceptions import SLDBStoreError, SLDBStoreNotFoundError
from sldb.store.layout import store_exists
from sldb.store.models.store_index import StoreIndex


def check_other_exists(other: Path) -> None:
    """Refuse to link a directory that holds no store."""
    if not store_exists(other):
        raise SLDBStoreNotFoundError(f"No store at {other}")


def check_not_self(store_path: Path, other: Path) -> None:
    """Refuse to link a store into itself."""
    if store_path.resolve() == other:
        raise SLDBStoreError(f"A store cannot link to itself: {other}")


def check_link_name(name: str) -> None:
    """Refuse an alias `alias:doc` references could not name, and the reserved `local`."""
    if not LINK_NAME.match(name) or name == LOCAL:
        raise SLDBStoreError(f"Invalid link name '{name}': use letters, digits, '.', '_' or '-' (starting with a letter or digit), not 'local'. Pass --name.")


def check_store_linked(idx: StoreIndex, name: str) -> None:
    """Refuse a link name the store index already uses."""
    if any(s.name == name for s in idx.stores):
        raise SLDBStoreError(f"Store '{name}' already linked.")
