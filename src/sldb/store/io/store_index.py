from pathlib import Path

from sldb.store.layout import legacy_store_index_path, store_index_path
from sldb.store.models import StoreIndex
from sldb.store.io.utils import yaml_load


class StoreIndexIO:
    """The YAML store index a store had before the SQLite index: read once, by the migration
    that builds the index (`sldb.store.index_build`), never written."""

    @staticmethod
    def load(store_path: Path) -> StoreIndex:
        for index_file in (store_index_path(store_path), legacy_store_index_path(store_path)):
            if index_file.is_file():
                return StoreIndex(**(yaml_load(index_file.read_text(encoding="utf-8")) or {}))
        raise FileNotFoundError(f"No store index at {store_path}")
