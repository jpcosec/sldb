from pathlib import Path

from sldb.store.layout import store_exists


def global_store_path() -> Path:
    return Path.home() / ".sldb"


def _work_tree(current: Path) -> tuple[Path, Path | None] | None:
    """`(work tree root, main checkout root or None)` of the git work tree holding `current`,
    read from the filesystem (no git process): the nearest ancestor with a `.git` entry is the
    root. A `.git` file is a linked work tree when its `gitdir` has a `commondir`; the main
    checkout is that common directory's parent. None outside git."""
    for directory in [current, *current.parents]:
        marker = directory / ".git"
        if marker.is_dir():
            return directory, None
        if marker.is_file():
            return directory, _linked_main_root(marker, directory)
    return None


def _linked_main_root(marker: Path, directory: Path) -> Path | None:
    """The main checkout root of the linked work tree `marker` names, or None for a plain
    `.git` file or a submodule (whose `gitdir` has no `commondir`)."""
    text = marker.read_text(encoding="utf-8", errors="replace").strip()
    if not text.startswith("gitdir:"):
        return None
    gitdir = _under(Path(text.split(":", 1)[1].strip()), directory)
    commondir = gitdir / "commondir"
    if not commondir.is_file():
        return None
    common = _under(Path(commondir.read_text(encoding="utf-8").strip()), gitdir)
    return common.resolve().parent


def _under(path: Path, base: Path) -> Path:
    return path if path.is_absolute() else (base / path)


def find_local_store(start: Path | None = None) -> Path | None:
    stores = ancestor_stores(start)
    return stores[0] if stores else None


def find_project_store(start: Path | None = None) -> Path | None:
    """Find the closest project store, reserving the home store for fallback.

    Inside a git work tree the search stops at that work tree's root: a store in a
    folder above it is never taken, except the main checkout's own store when
    `start` is in a linked work tree that has no store of its own (repos that keep
    `.sldb` out of git, so a fresh work tree does not carry one).
    """
    global_store = global_store_path().resolve()
    for store in ancestor_stores(start):
        if store != global_store:
            return store
    return None


def ancestor_stores(start: Path | None = None) -> list[Path]:
    """Valid stores from `start` outward, nearest first, without mutation.

    Outside git this is every `.sldb` in `start` and its ancestors. Inside a git
    work tree it is the stores between `start` and the work tree root, followed by
    the main checkout's store when `start` is in a linked work tree: a superior
    folder's store that is not that main checkout is never included.
    """
    current = (start or Path.cwd()).resolve()
    chain = [current, *current.parents]
    tree = _work_tree(current)
    if tree is None:
        return [candidate for directory in chain if store_exists(candidate := directory / ".sldb")]
    toplevel, main_root = tree
    stores = _stores_within(chain, toplevel)
    _append_main_store(stores, toplevel, main_root)
    return stores


def _stores_within(chain: list[Path], toplevel: Path) -> list[Path]:
    stores = []
    for directory in chain:
        candidate = directory / ".sldb"
        if store_exists(candidate):
            stores.append(candidate)
        if directory == toplevel:
            break
    return stores


def _append_main_store(stores: list[Path], toplevel: Path, main_root: Path | None) -> None:
    if main_root is None or main_root == toplevel:
        return
    candidate = main_root / ".sldb"
    if candidate not in stores and store_exists(candidate):
        stores.append(candidate)
