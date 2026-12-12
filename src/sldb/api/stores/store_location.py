"""The resolved location of one sldb store, as returned by `open_store`.

Also the object a caller holds to read where a store keeps its indexes: the layout and
index reads that only need the store's directory are its methods, so a consumer does not
import them one by one from `sldb.store`.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field

from sldb.api.stores.indexed_documents import indexed_documents, indexed_entries, indexed_payload
from sldb.store import layout
from sldb.store.io import load_semantic_index
from sldb.store.models import SemanticIndex

#: Stores whose index this process is building right now, by resolved store path: opening
#: one of them (a nested `open_store`, as `add_model` does while `apply_models` registers
#: the declared models) must reuse the location being built instead of resolving and
#: probing the index again (`store_exists` reopens the very index the build is writing).
#: Registered by `index_build.building`, the only place that builds an index.
_BUILDING_LOCATIONS: dict[str, StoreLocation] = {}


def building_location(store_path: str | Path) -> StoreLocation | None:
    """The location of `store_path` while this process builds its index, else None."""
    return _BUILDING_LOCATIONS.get(str(Path(store_path).resolve()))


def register_building_location(location: StoreLocation) -> None:
    _BUILDING_LOCATIONS[str(Path(location.store_path).resolve())] = location


def unregister_building_location(store_path: str | Path) -> None:
    _BUILDING_LOCATIONS.pop(str(Path(store_path).resolve()), None)


class StoreLocation(BaseModel):
    """Where a store lives once a store argument (path, alias or nothing) has been resolved."""

    store_path: Path = Field(
        description="Absolute path of the store's `.sldb` directory, where its indexes live."
    )
    project_root: Path = Field(
        description="Directory that document and model paths recorded in the store are relative to."
    )

    @classmethod
    def at(cls, store_path: str | Path) -> StoreLocation:
        """The location of the store at `store_path`, without opening an operation over it
        (`open_store` does that). The project root is the directory holding the store."""
        path = Path(store_path)
        return cls(store_path=path, project_root=layout.project_root(path))

    def semantic_index_path(self) -> Path:
        """The legacy single-file semantic index, in the store's cache directory."""
        return layout.semantic_index_path(self.store_path)

    def edges_shards_dir(self, model_name: str) -> Path:
        """The folder holding one edges shard per document of `model_name`."""
        return layout.edges_shards_dir(self.store_path, model_name)

    def load_semantic_index(self) -> SemanticIndex:
        """The store's semantic index, composed from its per-document shards."""
        return load_semantic_index(self.store_path)

    def indexed_documents(self) -> list[dict[str, str]]:
        """`{name, model, path}` of every tracked document, read from the indexes alone."""
        return indexed_documents(self.store_path)

    def indexed_entries(self) -> list[dict[str, Any]]:
        """`{name, model, path, source_hash, mtime_ns, size}` of every tracked document in one query."""
        return indexed_entries(self.store_path)

    def indexed_payload(self, model: str, name: str) -> dict[str, Any] | None:
        """The indexed row and projected payload for `(model, name)`, or None."""
        return indexed_payload(self.store_path, model, name)
