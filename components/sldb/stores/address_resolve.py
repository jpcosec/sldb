"""One resolver: any address of the grammar to what it names (docs/addressability_model.md, AD03)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sldb.store.address import Address
from sldb.store.address_format import format_address
from sldb.store.address_legacy import normalize_legacy
from sldb.store.edge_index.federation import federated_stores
from sldb.stores.address_not_found import AddressNotFound
from sldb.stores.address_resolve_one import resolve_one
from sldb.stores.address_resolve_patterns import resolve_pattern
from sldb.stores.address_resolve_semantic import resolve_semantic
from sldb.stores.open_store import open_store


def resolve_address(store: str | Path | None, address: str | Address) -> Any:
    """What `address` names in `store` or in the store it links under the address's prefix.

    A canonical address or any old spelling is accepted. One thing resolves to a mapping with
    its canonical `address` and `kind`; a meaning, a family or a wildcard resolves to the sorted
    list of the canonical addresses it matches. A missing thing raises `AddressNotFound`.
    """
    parsed = address if isinstance(address, Address) else normalize_legacy(address)
    store_path = _owner(open_store(store, mode="readonly").store_path, parsed)
    if parsed.space == "se":
        return resolve_semantic(store_path, parsed)
    return resolve_pattern(store_path, parsed) if parsed.is_pattern else resolve_one(store_path, parsed)


def _owner(store_path: Path, address: Address) -> Path:
    if address.store is None:
        return store_path
    for path, name in federated_stores(store_path, include_linked=True):
        if name == address.store:
            return path
    raise AddressNotFound(format_address(address), f"store linked as {address.store!r}")
