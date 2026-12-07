from pathlib import Path

from sldb.store.models import ModelsIndex
from sldb.store.io.utils import yaml_load


class ModelsIndexIO:
    """A model node's legacy YAML file, read only by the migration to the SQLite index."""

    @staticmethod
    def load(path: Path) -> ModelsIndex:
        return ModelsIndex(**(yaml_load(path.read_text(encoding="utf-8")) or {}))
