"""`sldb stores add`: CLI adapter over `sldb.api.link_store`."""
from __future__ import annotations
from typing import Any
from sldb.api.stores.link_store import link_store
from sldb.api.stores.unlink_store import unlink_store

def add_store(args: Any) -> int:
    linked = link_store(args.store, args.path, args.name, replace=getattr(args, "replace", False), raw=str(args.path))
    print(f"Linked '{linked.name}' at {linked.path}")
    return 0


def remove_store(args: Any) -> int:
    removed = unlink_store(args.store, args.name)
    print(f"Removed link '{removed.name}' (was {removed.path})")
    return 0
