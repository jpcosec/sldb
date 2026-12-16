"""The lookups the resolver is built from: each reads the store's index or one document and
raises `AddressNotFound`, naming the address, when the thing is not there."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sldb.store.address import Address
from sldb.stores.address_not_found import AddressNotFound
from sldb.stores.address_values import section_rows, walk_value
from sldb.stores.documents.document_render import extract_document_payload
from sldb.stores.resolve_indexed_document import indexed_model_bases, resolve_indexed_document
from sldb.stores.schema.describe_field import describe_model_fields
from sldb.stores.schema.model_registry.registration_query import is_model_registered
from sldb.stores.schema.model_registry.load_registered_model import registered_model


def model_bases(store_path: Path, model: str, text: str) -> list[str]:
    """The model's bases, nearest first; the model must be registered."""
    if not is_model_registered(store_path, model):
        raise AddressNotFound(text, f"model {model!r}")
    return indexed_model_bases(store_path).get(model, [])


def model_field(store_path: Path, address: Address, text: str) -> dict[str, Any]:
    """The schema of the model's field the address names."""
    model_bases(store_path, address.model, text)
    fields = {f.name: f for f in describe_model_fields(registered_model(store_path, address.model, None)[0])}
    if address.model_field not in fields:
        raise AddressNotFound(text, f"field {address.model_field!r} in {address.model}")
    return fields[address.model_field].model_dump()


def document_row(store_path: Path, model: str, name: str, text: str) -> dict[str, str]:
    """`{name, model, path}` of the tracked document `model`/`name`."""
    row = resolve_indexed_document(store_path, model, name)
    if row is None:
        raise AddressNotFound(text, f"document {name!r} of {model}")
    return row


def value_at(store_path: Path, row: dict[str, str], path: tuple[str, ...], text: str) -> Any:
    """The value at `path` inside the document's payload."""
    payload = extract_document_payload(store_path, None, f"{row['model']}:{row['name']}")
    found, value = walk_value(payload, path)
    if not found:
        raise AddressNotFound(text, f"value at {'/'.join(path)} in {row['model']}/{row['name']}")
    return value


def section_of(store_path: Path, row: dict[str, str], section: str, text: str) -> dict[str, Any]:
    """`{title, heading_path, line_start, line_end}` of the document's section `section`."""
    for found in section_rows(store_path, row):
        if found["heading_path"] == section:
            return found
    raise AddressNotFound(text, f"section {section!r} in {row['model']}/{row['name']}")
