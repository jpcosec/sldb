"""The four old spellings of an address, normalised to the canonical form on the way in."""

from __future__ import annotations

import re

from sldb.store.address import Address
from sldb.store.address_error import AddressError
from sldb.store.address_parse import parse_address
from sldb.store.address_legacy_url import from_sldb_url, store_name as _store

_DOTTED = re.compile(r"^(?:([A-Za-z0-9_.-]+):)?st\.\{([^}]+)\}(?:\.(.*))?$")
_SEMANTIC = re.compile(r"^(?:([A-Za-z0-9_.-]+):)?(gse|se)\.(.+)$")
_DOC_REF = re.compile(r"^([A-Za-z_][A-Za-z0-9_-]*):([^/:]+)$")


def normalize_legacy(text: str) -> Address:
    """Parse a canonical address or one of the old spellings, always to the canonical address."""
    try:
        return parse_address(text)
    except AddressError:
        return _from_old_spelling(text)


def _from_old_spelling(text: str) -> Address:
    for convert in (from_sldb_url, _from_dotted, _from_docs_path, _from_semantic, _from_doc_ref):
        if (address := convert(text)) is not None:
            return address
    raise AddressError(text, "it is neither a canonical address nor one of the old spellings")


def _from_dotted(text: str) -> Address | None:
    match = _DOTTED.match(text)
    if not match:
        return None
    store, model, tail = _store(match.group(1)), match.group(2), match.group(3)
    family = model.endswith("+")
    parts = tail.split(".") if tail else []
    return _dotted_address(store, model.rstrip("+"), family, parts, text)


def _dotted_address(store, model, family, parts, raw) -> Address:
    if not parts:
        return Address(store=store, model=model, family=family)
    return Address(store=store, model=model, family=family, document=parts[0], field_path=tuple(parts[1:]))


def _from_docs_path(text: str) -> Address | None:
    if not text.startswith("docs/"):
        return None
    parts = text[len("docs/"):].split("/")
    if len(parts) < 2 or any(not part for part in parts):
        raise AddressError(text, "the docs/ spelling names no document")
    return Address(model=parts[0], document=parts[1], field_path=tuple(parts[2:]))


def _from_semantic(text: str) -> Address | None:
    match = _SEMANTIC.match(text)
    if not match:
        return None
    store = None if match.group(2) == "gse" else _store(match.group(1))
    return Address(store=store, space="se", tag=match.group(3))


def _from_doc_ref(text: str) -> Address | None:
    match = _DOC_REF.match(text)
    if not match:
        return None
    return Address(model=match.group(1), document=match.group(2))
