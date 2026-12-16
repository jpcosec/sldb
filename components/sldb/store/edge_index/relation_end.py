"""One end of a RelationDoc (AD06): an export id (`Model:name`), `file:<path>`, or any
structural address. An address inside a document (`st/Model/doc/field/...`,
`st/Model/doc#section`) ends at the document's node; the path inside it rides on the edge
(`source_path` / `target_path`), so the type check reads the document's model."""

from __future__ import annotations

from sldb.store.address_error import AddressError
from sldb.store.address_parse import parse_address
from sldb.store.edge_index.node_ids import doc_node_id, endpoint_node_id

_INSIDE = ("document", "value", "section")


def relation_end(value: str) -> tuple[str, str | None]:
    """(node id, path inside the document or None) of a RelationDoc end."""
    address = _address(value)
    if address is None:
        return endpoint_node_id(value), None
    store = f"{address.store}:" if address.store else ""
    node = doc_node_id(f"{store}{address.model}:{address.document}")
    return node, _path(address)


def _address(value: str):
    if "/" not in value or value.startswith("file:"):
        return None
    try:
        address = parse_address(value)
    except AddressError:
        return None
    return address if address.space == "st" and address.kind in _INSIDE and not address.is_pattern else None


def _path(address) -> str | None:
    if address.section is not None:
        return f"#{address.section}"
    return "/".join(address.field_path) or None
