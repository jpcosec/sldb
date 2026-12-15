"""Which store a build or an analysis targets, from what the caller gave: the `.sldb` it names
or the nearest project that declares one, and the graph backend that store declares."""

from __future__ import annotations

from pathlib import Path

from sldb.store.graph.backend import GraphBackend, make_backend
from sldb.stores.store_declaration import DECLARATION_FILE, declaration_path, load_declaration


def declared_graph_backend(store_path: str | Path | None = None) -> str:
    """The store's `graph_backend`, or `networkx` when it has no declaration or no key."""
    if store_path is None:
        return "networkx"
    path = Path(store_path)
    path = path / ".sldb" if path.name != ".sldb" and (path / ".sldb").is_dir() else path
    if not declaration_path(path).is_file():
        return "networkx"
    return load_declaration(path).graph_backend


def backend_for(store_path: str | Path | None = None) -> GraphBackend:
    """The backend the store declares; an absent declaration or key means networkx."""
    return make_backend(declared_graph_backend(store_path))


def declared_store(store_arg: str | None) -> tuple[Path, Path]:
    """`(store, project root)` of the store a build targets: `--store` (a `.sldb` directory or its project)
    or the nearest ancestor holding `.sldb/store.yaml` (a store only declared has no index for the usual discovery)."""
    if store_arg:
        store = Path(store_arg).resolve()
        store = store if store.name == ".sldb" else store / ".sldb"
        return store, store.parent
    for folder in (Path.cwd().resolve(), *Path.cwd().resolve().parents):
        if declaration_path(folder / ".sldb").is_file():
            return folder / ".sldb", folder
    raise FileNotFoundError(f"No .sldb/{DECLARATION_FILE} here or above {Path.cwd()}")
