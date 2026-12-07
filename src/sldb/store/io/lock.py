import contextlib
import fcntl
import os
from pathlib import Path

from sldb.store.layout import lock_path

_LOCK_TIMEOUT = 10
_HELD: dict[str, int] = {}  # resolved store path -> nesting depth of the lock this process holds


@contextlib.contextmanager
def _counted(key: str):
    """One more nesting level of the lock this process holds on `key`, dropped on exit."""
    _HELD[key] = _HELD.get(key, 0) + 1
    try:
        yield
    finally:
        _HELD[key] -= 1
        if not _HELD[key]:
            del _HELD[key]


class StoreIOLock:
    def __init__(self, store_path: Path):
        self.store_path = store_path

    @contextlib.contextmanager
    def acquire(self, wait: bool = False):
        """Hold the store lock. Re-entrant within the process: POSIX record locks belong to the
        process and closing any fd on the file drops them, so only the outermost acquire opens,
        locks and closes the fd; nested ones just count."""
        key = str(self.store_path.resolve())
        if _HELD.get(key):
            with _counted(key):
                yield
            return
        with self._locked_fd(wait), _counted(key), index_transaction(self.store_path):
            yield

    @contextlib.contextmanager
    def _locked_fd(self, wait: bool):
        lock_file = lock_path(self.store_path)
        lock_file.parent.mkdir(parents=True, exist_ok=True)
        lock_fd = os.open(lock_file, os.O_CREAT | os.O_RDWR, 0o644)
        try:
            self._lock(lock_fd, wait)
            yield
            fcntl.lockf(lock_fd, fcntl.LOCK_UN)
        finally:
            os.close(lock_fd)

    def _lock(self, lock_fd: int, wait: bool):
        flags = fcntl.LOCK_EX
        if not wait:
            flags |= fcntl.LOCK_NB
        try:
            fcntl.lockf(lock_fd, flags)
        except BlockingIOError:
            from sldb.store.exceptions import SLDBStoreError
            raise SLDBStoreError(f"Store at {self.store_path} is busy. Use --wait to block.")


@contextlib.contextmanager
def index_transaction(store_path: Path):
    """One SQLite transaction over the store's index for the whole block (nested blocks join
    it): a write operation commits every row it wrote at once, or none of them. On a rollback
    the in-process copies of what it wrote are forgotten."""
    from sldb.store.io import index_db

    db = index_db.db_of(store_path)
    if not db.in_transaction:
        db.on_rollback.append(forget_index_caches)
    with db.transaction():
        yield


def forget_index_caches() -> None:
    from sldb.store import documents_hash
    from sldb.store.io import invalidate_index_cache
    from sldb.store.io.shards import invalidate_shard_cache

    invalidate_index_cache()
    invalidate_shard_cache()
    documents_hash.new_operation(None)
