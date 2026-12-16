"""The `sldb://` spelling of an address, normalised to the canonical form."""

from __future__ import annotations

from sldb.store.address import Address
from sldb.store.address_error import AddressError
from sldb.store.address_parse import parse_address


def store_name(name: str | None) -> str | None:
    """The store prefix of an old spelling: `local` (or none) is the store at hand."""
    return None if name in (None, "local") else name


def from_sldb_url(text: str) -> Address | None:
    if not text.startswith("sldb://"):
        return None
    kind, _, rest = text[len("sldb://"):].partition("/")
    handlers = {"store": _url_store, "model": _url_model, "document": _url_document, "field": _url_field, "section": _url_section, "semantic_tag": _url_tag}
    if kind not in handlers:
        raise AddressError(text, f"the sldb:// kind {kind!r} names no address form")
    return handlers[kind](rest, text)


def _url_store(rest: str, raw: str) -> Address:
    if rest:
        raise AddressError(raw, "the store address names no model")
    return Address()


def _url_model(rest: str, raw: str) -> Address:
    return parse_address(f"st/{_one(rest, raw)}")


def _url_tag(rest: str, raw: str) -> Address:
    return parse_address(f"se/{_one(rest, raw)}")


def _one(rest: str, raw: str) -> str:
    if not rest or "/" in rest:
        raise AddressError(raw, "the address has a missing or extra segment")
    return rest


def _export_parts(rest: str, raw: str) -> tuple[str | None, str, str]:
    parts = rest.split(":")
    if len(parts) == 2:
        return None, parts[0], parts[1]
    if len(parts) == 3:
        return store_name(parts[0]), parts[1], parts[2]
    raise AddressError(raw, "the document reference is not Model:name")


def _url_document(rest: str, raw: str) -> Address:
    store, model, name = _export_parts(_one(rest, raw), raw)
    return Address(store=store, model=model, document=name)


def _url_field(rest: str, raw: str) -> Address:
    model, dot, field = _one(rest, raw).partition(".")
    if not dot:
        raise AddressError(raw, "the field reference is not Model.field")
    return Address(model=model, model_field=field)


def _url_section(rest: str, raw: str) -> Address:
    ref, mark, section = rest.partition("#")
    store, model, name = _export_parts(ref, raw)
    if not mark or not section:
        raise AddressError(raw, "the section address has no section")
    return Address(store=store, model=model, document=name, section=section)
