"""Rewriting the resolvable absolute references a scan found (`--apply`), in one transaction that
restores every document when any write fails."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any
from sldb.api.stores.scan_absolute_refs import scan_absolute_refs


def rewrite_absolute_refs(store_path: Path, project_root: Path, pythonpath: str | None = None, *, subjects: set[str] | None = None) -> list[dict[str, Any]]:
    """Rewrite every resolvable absolute reference (`--apply`), in one transaction.

    Returns one `{subject, field, value, replacement, ok}` per rewritten entry, restricted
    to `subjects` (`Model:document`) when given; on any failure the transaction restores
    every document and each entry is reported with `ok` False.
    """
    entries = [e for e in scan_absolute_refs(store_path, project_root, pythonpath) if e["replacement"] is not None]
    if subjects is not None:
        entries = [e for e in entries if f"{e['model']}:{e['document']}" in subjects]
    ran = [{"subject": f"{e['model']}:{e['document']}", "field": e["field"], "value": e["value"], "replacement": e["replacement"], "ok": True} for e in entries]
    if entries and not _written(store_path, pythonpath, entries):
        for item in ran:
            item["ok"] = False
    return ran


def _written(store_path: Path, pythonpath: str | None, entries: list[dict[str, Any]]) -> bool:
    """Write the rewritten payloads in one transaction; False when it failed (and restored every document)."""
    from sldb.api.documents.transaction import transaction

    try:
        with transaction(store_path, pythonpath) as tx:
            for path, payload in _payloads(entries):
                tx.update(path, payload)
    except Exception:  # noqa: BLE001 - the transaction already restored every document
        return False
    return True


def _replace(payload: dict[str, Any], entry: dict[str, Any]) -> None:
    """Write one entry's replacement into the payload: the field, or its list item."""
    if entry["index"] is None:
        payload[entry["field"]] = entry["replacement"]
        return
    values = payload.get(entry["field"])
    if isinstance(values, list) and entry["index"] < len(values):
        values[entry["index"]] = entry["replacement"]


def _payloads(entries: list[dict[str, Any]]) -> list[tuple[str, dict[str, Any]]]:
    """`(document path, new payload)` per document, with its entries' replacements applied."""
    grouped: dict[tuple[str, str], dict[str, Any]] = {}
    for entry in entries:
        key = (entry["model"], entry["document"])
        if key not in grouped:
            grouped[key] = {"path": entry["path"], "payload": json.loads(json.dumps(entry["payload"]))}
        _replace(grouped[key]["payload"], entry)
    return [(group["path"], group["payload"]) for group in grouped.values()]
