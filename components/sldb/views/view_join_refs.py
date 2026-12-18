"""How a join finds the row a reference names, among one section's rows."""

from __future__ import annotations

from pathlib import PurePosixPath
from typing import Any


class RowIndex:
    """The rows of a section, found by export id, address, name, path, file stem, payload `id`
    or what follows the last `:` of the reference, in that order."""

    def __init__(self, rows: list[dict[str, Any]]) -> None:
        self.rows = rows
        self._keys: list[dict[str, dict[str, Any]]] = [{}, {}, {}, {}, {}, {}]
        for row in rows:
            for slot, key in enumerate(_keys_of(row)):
                if key:
                    self._keys[slot].setdefault(key, row)

    def resolve(self, ref: str) -> dict[str, Any] | None:
        """The row `ref` names, or None."""
        ref = ref.strip()
        for candidate in (ref, ref.rsplit(":", 1)[-1]):
            for keys in self._keys:
                if candidate in keys:
                    return keys[candidate]
        return None

    def with_field(self, field: str, value: str) -> list[dict[str, Any]]:
        """The rows whose field `field` equals `value` (or names it as `Model:value`)."""
        return [row for row in self.rows if value and str(row["fields"].get(field) or "").rsplit(":", 1)[-1] == value]


def _keys_of(row: dict[str, Any]) -> tuple[str, ...]:
    path = str(row.get("path") or "")
    stem = PurePosixPath(path).stem if path else ""
    return (row["export_id"], str(row.get("address") or ""), row["name"], path, stem, str(row["fields"].get("id") or ""))
