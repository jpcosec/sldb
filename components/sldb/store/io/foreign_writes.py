"""Writes another process made to a store's index, told apart from this process's own.

The index's generation moves on every committed write (`index_schema.next_rev`). This
process notes each generation it stamps itself; a generation it neither stamped nor saw
before is someone else's write (the MCP server, a CLI command, another session), and the
caller starts a new operation on that store so its per-operation caches revalidate against
the disk. A long-lived process calling `sldb.api` thus sees what another process wrote."""

from __future__ import annotations

from sldb.ports.process_caches import register_process_cache

# index file -> the last generation this process accounted for; forgetting it is safe, since
# the next look then finds no foreign write and the caches it guards are forgotten with it
_KNOWN: dict[str, int] = register_process_cache("store.io.foreign_writes._KNOWN", {}, clear_all_for_store=True)


def note_own(db_path: str, generation: int) -> None:
    """This process stamped `generation`; it is its own when it follows the last one known."""
    if _KNOWN.get(db_path) == generation - 1:
        _KNOWN[db_path] = generation


def foreign_since(db_path: str, generation: int) -> bool:
    """Whether `generation` (read now) carries a write this process did not make since it last
    looked; remembers it either way. The first look finds none."""
    seen = _KNOWN.get(db_path)
    _KNOWN[db_path] = generation
    return seen is not None and seen != generation
