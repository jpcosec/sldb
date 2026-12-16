"""Resolving an address that names one structural thing: the store, a model, a model's field,
a document, a value or a section."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sldb.store.address import Address
from sldb.store.address_format import format_address
from sldb.stores.address_resolve_parts import document_row, model_bases, model_field, section_of, value_at


def resolve_one(store_path: Path, address: Address) -> dict[str, Any]:
    """`{address, kind, ...}` of the one thing `address` names; `AddressNotFound` when it is missing."""
    text = format_address(address)
    found = {"address": text, "kind": address.kind}
    if address.kind == "store":
        return {**found, "store_path": str(store_path)}
    if address.kind == "model":
        return {**found, "model": address.model, "bases": model_bases(store_path, address.model, text)}
    if address.kind == "model_field":
        return {**found, "model": address.model, "field": model_field(store_path, address, text)}
    return {**found, **_in_document(store_path, address, text)}


def _in_document(store_path: Path, address: Address, text: str) -> dict[str, Any]:
    row = document_row(store_path, address.model, address.document, text)
    if address.kind == "value":
        return {"model": row["model"], "name": row["name"], "value": value_at(store_path, row, address.field_path, text)}
    if address.kind == "section":
        return {"model": row["model"], "name": row["name"], **section_of(store_path, row, address.section, text)}
    return {"model": row["model"], "name": row["name"], "path": row["path"]}
