"""`sldb stores rebuild-index`: the store's SQLite index built again from its sources (the
declaration and the Markdown), whatever it held (`sldb.api.stores.index_build`); `store.yaml`'s
include rules are joined first when git left conflict markers in them.

Every hash is recomputed: the documents', each model's roster and contract, the store root."""

from __future__ import annotations

from pathlib import Path

import yaml

from sldb.api.stores.derived_recovery import recovered_data
from sldb.api.stores.index_build import build_index
from sldb.api.stores.store_declaration import declaration_path
from sldb.api.stores.store_file_merge import merge_declaration_data
from sldb.store.io.derived_guard import has_conflict_markers
from sldb.store.io import invalidate_index_cache, load_store_index, store_lock
from sldb.store.layout import project_root, store_exists


def rebuild_index(store: str | Path | None = None) -> dict[str, list[str]]:
    """Rebuild the store's index from its sources.

    Args:
        store: The `.sldb` directory (or its project), or None for the nearest one.

    Returns:
        `repaired`: the declaration when it had conflict markers; `models`: every model
        whose node was recomputed.
    """
    store_path, repaired = locate_store(store), []
    with store_lock(store_path, wait=True):
        _repair_declaration(store_path, repaired)
        build_index(store_path, project_root(store_path))
    invalidate_index_cache()
    return {"repaired": repaired, "models": [m.name for m in load_store_index(store_path).models]}


def locate_store(store: str | Path | None) -> Path:
    """The store directory, found without reading its (possibly broken) index."""
    start = Path(store).resolve() if store else Path.cwd().resolve()
    for folder in (start, *start.parents):
        for candidate in (folder, folder / ".sldb"):
            if candidate.name.startswith(".sldb") and store_exists(candidate):
                return candidate
    raise FileNotFoundError(f"No .sldb store at or above {start}")


def _repair_declaration(store_path: Path, repaired: list[str]) -> None:
    """`store.yaml` is source, not derived, but conflict markers in it are only two include
    lists side by side: joined as the merge driver joins them (`merge_declaration_data`)."""
    path = declaration_path(store_path)
    if path.is_file() and has_conflict_markers(path.read_text(encoding="utf-8", errors="replace")):
        data, _ = recovered_data(path, merge_declaration_data)
        path.write_text(yaml.safe_dump(data, sort_keys=False, allow_unicode=True, width=100), encoding="utf-8")
        repaired.append(str(path))
