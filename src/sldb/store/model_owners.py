"""`model_origin.owner_entry` for every entry of one store at once: each link is resolved, and
its owner's registry read, once per alias instead of once per inherited model (a desk inherits
some thirty models from deskops, and `open_store` asks for all of them)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sldb.store.io import load_store_index
from sldb.store.model_origin import linked_store


class Owners:
    """`owners(entry)` is `owner_entry(store_path, entry)`."""

    def __init__(self, store_path: Path):
        self.store_path, self.by_alias = store_path, {}

    def __call__(self, entry: Any) -> tuple[Path, Any] | None:
        if not entry.origin:
            return None
        owner, owned = self._alias(entry.origin)
        found = owned.get(entry.name)
        return (owner, found) if owner is not None and found is not None else None

    def _alias(self, alias: str) -> tuple[Path | None, dict[str, Any]]:
        if alias not in self.by_alias:
            owner = linked_store(self.store_path, alias)
            models = load_store_index(owner, copy=False).models if owner is not None else []
            owned: dict[str, Any] = {}
            for m in (m for m in models if not m.origin):
                owned.setdefault(m.name, m)  # the first it owns under that name, as owner_entry finds it
            self.by_alias[alias] = (owner, owned)
        return self.by_alias[alias]
