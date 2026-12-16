"""Printing an address: the canonical form every output of sldb uses."""

from __future__ import annotations

from sldb.store.address import Address


def format_address(address: Address) -> str:
    """The canonical text of `address`; parsing it gives the same address back."""
    prefix = f"{address.store}:" if address.store else ""
    return _format_semantic(address, prefix) if address.space == "se" else _format_structural(address, prefix)


def _format_semantic(address: Address, prefix: str) -> str:
    return f"{prefix}se" if address.tag is None else f"{prefix}se/{address.tag}"


def _format_structural(address: Address, prefix: str) -> str:
    if address.model is None:
        return f"{prefix}st"
    head = f"{prefix}st/{address.model}{'+' if address.family else ''}"
    if address.model_field is not None:
        return f"{head}/@{address.model_field}"
    if address.document is None:
        return head
    return _format_document(address, head)


def _format_document(address: Address, head: str) -> str:
    document = f"{head}/{address.document}"
    if address.section is not None:
        return f"{document}#{address.section}"
    return "/".join((document, *address.field_path)) if address.field_path else document
