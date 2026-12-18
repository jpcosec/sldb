"""The old spellings of an address, retired by AD09: `sldb://...`, `st.{Model}...`, `se.<tag>` /
`gse.<tag>` and `docs/<Model>/<name>`. They are recognised only to name the canonical address
in the refusal, and for the migration commands (`sldb edges canonicalize`), which rewrite them."""

from __future__ import annotations

import re

from sldb.store.address import Address
from sldb.store.address_error import AddressError
from sldb.store.address_legacy_url import from_sldb_url, store_name as _store

_DOTTED = re.compile(r"^(?:([A-Za-z0-9_.-]+):)?st\.\{([^}]+)\}(?:\.(.*))?$")
_SEMANTIC = re.compile(r"^(?:([A-Za-z0-9_.-]+):)?(gse|se)\.(.+)$")


def migrated(text: str) -> Address | None:
    """The canonical address an old spelling stands for; None when `text` is no old spelling."""
    for convert in (from_sldb_url, _from_dotted, _from_docs_path, _from_semantic):
        if (address := convert(text)) is not None:
            return address
    return None


def refuse_retired(text: str) -> None:
    """Raise `AddressError` naming the canonical address when `text` is an old spelling."""
    from sldb.store.address_format import format_address

    if isinstance(text, str) and (address := migrated(text)) is not None:
        raise AddressError(text, f"this spelling was retired (AD09); write {format_address(address)}")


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

