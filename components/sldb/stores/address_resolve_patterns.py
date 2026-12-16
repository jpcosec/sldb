"""Resolving a family or a wildcard: the sorted list of the canonical addresses it matches."""

from __future__ import annotations

from dataclasses import replace
from fnmatch import fnmatchcase
from pathlib import Path

from sldb.store.address import Address
from sldb.store.address_format import format_address
from sldb.stores.address_resolve_parts import model_bases
from sldb.stores.address_values import expand_paths
from sldb.stores.documents.document_render import extract_document_payload
from sldb.stores.indexed_documents import indexed_documents
from sldb.stores.resolve_indexed_document import indexed_model_bases


def resolve_pattern(store_path: Path, address: Address) -> list[str]:
    """The canonical addresses of every model, document or value the pattern matches."""
    text = format_address(address)
    model_bases(store_path, address.model, text)
    models = _family(store_path, address.model) if address.family else [address.model]
    if address.document is None:
        return sorted(format_address(Address(store=address.store, model=m)) for m in models)
    rows = [r for r in indexed_documents(store_path) if r["model"] in models and fnmatchcase(r["name"], address.document)]
    return sorted(a for row in rows for a in _matches(store_path, address, row))


def _family(store_path: Path, model: str) -> list[str]:
    bases = indexed_model_bases(store_path)
    return sorted({model, *(m for m, chain in bases.items() if model in chain)})


def _matches(store_path: Path, address: Address, row: dict[str, str]) -> list[str]:
    exact = replace(address, model=row["model"], family=False, document=row["name"])
    if not address.field_path:
        return [format_address(exact)]
    payload = extract_document_payload(store_path, None, f"{row['model']}:{row['name']}")
    return [format_address(replace(exact, field_path=p)) for p in expand_paths(payload, address.field_path)]


