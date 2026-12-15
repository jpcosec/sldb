"""Which pending items of SLDB an answer must declare."""

from __future__ import annotations


def level_pending(level: int) -> list[dict[str, str]]:
    """Nothing per level is pending any more: the store-hash precondition the
    proposal carries is enforced by `apply_batch` itself (under the store
    lock), at every level, so no answer needs to declare it missing."""
    return []
