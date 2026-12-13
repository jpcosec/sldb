from pathlib import Path
from sldb.ports.git import git_output
from sldb.store.layout import store_exists


def global_store_path() -> Path:
    return Path.home() / ".sldb"


def _git_cwd(start: Path) -> Path:
    """A directory git can run from for `start` (itself, or its parent when it is a file)."""
    return start if start.is_dir() else start.parent


def _git_toplevel(start: Path) -> Path | None:
    """The work-tree root holding `start`; None outside a git work tree or without git."""
    out = git_output(_git_cwd(start), "rev-parse", "--show-toplevel")
    return Path(out.strip()).resolve() if out and out.strip() else None


def _main_checkout_root(start: Path) -> Path | None:
    """The root of the main checkout of `start`'s repository (`--git-common-dir`'s parent).

    In a linked work tree that is the checkout that owns the common `.git` directory;
    in the main checkout it is the work tree itself. A relative `--git-common-dir` is
    relative to the directory git ran from.
    """
    cwd = _git_cwd(start)
    out = git_output(cwd, "rev-parse", "--git-common-dir")
    if not out or not out.strip():
        return None
    common_dir = Path(out.strip())
    if not common_dir.is_absolute():
        common_dir = cwd / common_dir
    return common_dir.resolve().parent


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
    toplevel = _git_toplevel(current)
    chain = [current, *current.parents]
    if toplevel is None or toplevel not in chain:
        return [candidate for directory in chain if store_exists(candidate := directory / ".sldb")]
    stores: list[Path] = []
    for directory in chain:
        candidate = directory / ".sldb"
        if store_exists(candidate):
            stores.append(candidate)
        if directory == toplevel:
            break
    main_root = _main_checkout_root(current)
    if main_root is not None and main_root != toplevel:
        candidate = main_root / ".sldb"
        if candidate not in stores and store_exists(candidate):
            stores.append(candidate)
    return stores
