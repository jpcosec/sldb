"""The store's link predicates (`name`, `axis`, `description`): what `[predicate:: [[target]]]`
in a document's text may name. Kept in the store index; `export_predicates` and
`sync_predicates` keep them in a versioned YAML file (name -> {axis, description})."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sldb.api.stores.open_store import open_store
from sldb.core.exceptions import SLDBStoreError
from sldb.store.io import load_store_index, save_store_index
from sldb.store.models import PredicateEntry
from sldb.store.predicates import validate_predicate, validate_predicates


def list_predicates(store: str | Path | None) -> list[PredicateEntry]:
    """Every predicate of the store, sorted by name."""
    return sorted(load_store_index(open_store(store, mode="readonly").store_path).predicates, key=lambda e: e.name)


def predicate(store: str | Path | None, name: str) -> PredicateEntry:
    """One predicate; SLDBStoreError when it is not registered."""
    found = next((e for e in list_predicates(store) if e.name == name), None)
    if found is None:
        raise SLDBStoreError(f"Predicate '{name}' is not registered.")
    return found


def add_predicate(store: str | Path | None, name: str, axis: str, description: str = "") -> PredicateEntry:
    """Register a predicate; its axis is upper-cased. Refused when it exists or is invalid."""
    sp = open_store(store).store_path
    idx = load_store_index(sp)
    if any(e.name == name for e in idx.predicates):
        raise SLDBStoreError(f"Predicate '{name}' already exists.")
    entry = PredicateEntry(name=name, axis=axis.upper(), description=description or "")
    if errors := validate_predicate(entry):
        raise SLDBStoreError(" ".join(errors))
    idx.predicates.append(entry)
    _save(sp, idx)
    return entry


def remove_predicate(store: str | Path | None, name: str) -> None:
    """Unregister a predicate; SLDBStoreError when it is not registered."""
    sp = open_store(store).store_path
    idx = load_store_index(sp)
    kept = [e for e in idx.predicates if e.name != name]
    if len(kept) == len(idx.predicates):
        raise SLDBStoreError(f"Predicate '{name}' is not registered.")
    idx.predicates = kept
    _save(sp, idx)


def check_predicates(store: str | Path | None, name: str | None = None) -> list[str]:
    """The errors of every predicate, or of `name` alone (SLDBStoreError when unregistered)."""
    entries = [predicate(store, name)] if name else list_predicates(store)
    return validate_predicates(entries)


def export_predicates(store: str | Path | None) -> dict[str, dict[str, str]]:
    """The predicates as the file `sync_predicates` reads: name -> {axis, description}."""
    return {e.name: {"axis": e.axis, "description": e.description} for e in list_predicates(store)}


def sync_predicates(store: str | Path | None, mapping: dict[str, Any], prune: bool = False) -> dict[str, list[str]]:
    """Make the store's predicates match `mapping` (name -> {axis, description}): create and
    update, and with `prune` remove the rest. The names per kind of change."""
    wanted = _validated_predicates(mapping)
    sp = open_store(store).store_path
    idx = load_store_index(sp)
    idx.predicates, report = _plan(idx.predicates, wanted, prune)
    if any(report.values()):
        _save(sp, idx)
    return report


def _validated_predicates(mapping: dict) -> list[PredicateEntry]:
    """Las predicates del archivo, válidas: SLDBStoreError si el archivo no es un mapa o si alguna no valida."""
    if not isinstance(mapping, dict):
        raise SLDBStoreError("The predicates file must map name -> {axis, description}.")
    wanted = _wanted_predicates(mapping)
    if errors := validate_predicates(wanted):
        raise SLDBStoreError(" ".join(errors))
    return wanted


def _wanted_predicates(mapping: dict) -> list[PredicateEntry]:
    """Las `PredicateEntry` que el archivo de predicados declara, con el eje en mayúsculas."""
    return [PredicateEntry(name=n, axis=str((v or {}).get("axis", "")).upper(), description=str((v or {}).get("description", ""))) for n, v in mapping.items()]


def _plan(current: list[PredicateEntry], wanted: list[PredicateEntry], prune: bool) -> tuple[list[PredicateEntry], dict[str, list[str]]]:
    cur, want = {e.name: e for e in current}, {e.name: e for e in wanted}
    report = {"created": [n for n in want if n not in cur], "updated": [n for n in want if n in cur and cur[n] != want[n]],
              "removed": [n for n in cur if prune and n not in want]}
    keep = [e for n, e in cur.items() if n not in want and n not in report["removed"]]
    return keep + list(want.values()), report


def _save(sp: Path, idx) -> None:
    """The index and the declaration (`declaration_sync`): the index alone is derived."""
    from sldb.api.stores.declaration_links import declare_predicates

    save_store_index(sp, idx)
    declare_predicates(sp, idx.predicates)
