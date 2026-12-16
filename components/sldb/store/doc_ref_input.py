"""Any writing of a document, read as the reference the stores resolve (AD07).

The canonical address `st/Model/name` (`store:st/Model/name` in a linked store) becomes the
`Model:name` (`store:Model:name`) the resolvers already take; every other text, unchanged."""

from __future__ import annotations

from sldb.store.address_error import AddressError
from sldb.store.address_parse import parse_address


def doc_ref_of(text: str) -> str:
    """`[store:]Model:name` for a canonical document address; `text` itself otherwise."""
    if not text.startswith("st/") and ":st/" not in text:
        return text
    try:
        address = parse_address(text)
    except AddressError:
        return text
    if address.space != "st" or address.kind != "document" or address.is_pattern:
        return text
    return f"{address.store}:{address.model}:{address.document}" if address.store else f"{address.model}:{address.document}"
