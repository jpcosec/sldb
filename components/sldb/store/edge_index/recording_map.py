"""A read-only view of a dict that remembers every key asked for."""

from __future__ import annotations

from typing import Any


class RecordingMap:
    """A read-only view of a dict that remembers every key asked for."""

    __slots__ = ("data", "seen")

    def __init__(self, data: dict) -> None:
        self.data, self.seen = data, set()

    def __contains__(self, key: Any) -> bool:
        self.seen.add(key)
        return key in self.data

    def get(self, key: Any, default: Any = None) -> Any:
        self.seen.add(key)
        return self.data.get(key, default)
