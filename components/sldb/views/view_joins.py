"""`joins` (ViewDoc): a list of references a row holds, resolved against another section's rows.

Runs after every section has its rows and before `within` moves them, so a join reads each
section's rows as selected. Each entry is `{export_id, address, fields}` (plus `source` when
declared); see `ViewJoin` for `over`, `back_by`, `unresolved`, `complete` and `also`."""

from __future__ import annotations

from typing import Any

from sldb.views.view_join_refs import RowIndex


def apply_joins(view: Any, sections: dict[str, dict[str, Any]]) -> None:
    """Every declared join of every section, in place on its rows."""
    indexes: dict[str, RowIndex] = {}
    for section in view.sections:
        for join in getattr(section, "joins", []):
            index = indexes.setdefault(join.section, RowIndex(_rows(sections.get(join.section, {}))))
            for row in _rows(sections[section.key]):
                _join_row(row, join, index, sections)


def _join_row(row: dict[str, Any], join: Any, index: RowIndex, sections: dict[str, dict[str, Any]]) -> None:
    if join.over == "self":
        _join_holder(row, row, row["name"], row["fields"].get(join.from_field), join, index, _extra(join, sections))
        return
    for holder in row["fields"].get(join.over) or []:
        if isinstance(holder, dict):
            _join_holder(row, holder, str(holder.get("id") or holder.get("name") or ""), holder.get(join.from_field), join, index, [])


def _join_holder(row: dict[str, Any], holder: dict[str, Any], holder_id: str, refs: Any, join: Any, index: RowIndex, extra: list[str]) -> None:
    """The entries of one holder (the row or one mapping) under `join.as_`."""
    entries: list[dict[str, Any]] = []
    for ref in _listed(refs):
        _referenced(row, entries, ref, index.resolve(ref), join)
    if join.back_by:
        for found in sorted(index.with_field(join.back_by, holder_id), key=lambda r: r["path"]):
            _add(entries, found, join.source)
    for found in filter(None, map(index.resolve, extra)):
        _add(entries, found, join.also.source)
    holder[join.as_] = entries
    holder.update(_completion(entries, join.complete))


def _completion(entries: list[dict[str, Any]], field: str) -> dict[str, bool]:
    """`{field: every entry has it true}` when the join declares `complete`, else nothing."""
    return {field: all(bool(e.get(field, (e.get("fields") or {}).get(field))) for e in entries)} if field else {}


def _referenced(row: dict[str, Any], entries: list[dict[str, Any]], ref: str, found: dict[str, Any] | None, join: Any) -> None:
    """The entry of one reference: the row it names, or (with `unresolved: error`) the unresolved entry and its error."""
    if found is not None:
        _add(entries, found, join.source)
    elif join.unresolved == "error":
        entries.append({"ref": ref, "resolved": False, **({join.complete: False} if join.complete else {})})
        row.setdefault("errors", []).append({"reference": ref, "cause": join.error.replace("{as}", join.as_).replace("{ref}", ref)})


def _add(entries: list[dict[str, Any]], row: dict[str, Any], source: str) -> None:
    if any(e.get("export_id") == row["export_id"] for e in entries):
        return
    entries.append({"export_id": row["export_id"], "address": row.get("address"), "fields": row["fields"], **({"source": source} if source else {})})


def _extra(join: Any, sections: dict[str, dict[str, Any]]) -> list[str]:
    """The references `also` adds: from the first row of its section."""
    if join.also is None:
        return []
    first = next(iter(_rows(sections.get(join.also.section, {}))), None)
    return _listed(first["fields"].get(join.also.from_field)) if first else []


def _listed(value: Any) -> list[str]:
    values = value if isinstance(value, list) else [value]
    return [str(item) for item in values if isinstance(item, str) and item.strip()]


def _rows(result: dict[str, Any]) -> list[dict[str, Any]]:
    rows = list(result.get("rows", []))
    for group in result.get("groups", []):
        rows += group["rows"]
    return rows
