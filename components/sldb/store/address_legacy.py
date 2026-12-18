"""An address as given: the canonical form, or a document's export id (`Model:name`). The
old spellings (`sldb://`, `st.{}`, `se.`, `docs/<Model>/`) are refused naming the canonical
address (`address_retired`, AD09)."""

from __future__ import annotations

import re

from sldb.store.address import Address
from sldb.store.address_error import AddressError
from sldb.store.address_parse import parse_address
from sldb.store.address_retired import refuse_retired

_DOC_REF = re.compile(r"^([A-Za-z_][A-Za-z0-9_-]*):([^/:]+)$")


def normalize_legacy(text: str) -> Address:
    """Parse a canonical address or an export id `Model:name`, always to the canonical address."""
    try:
        return parse_address(text)
    except AddressError:
        refuse_retired(text)
        if (match := _DOC_REF.match(text)) is not None:
            return Address(model=match.group(1), document=match.group(2))
        raise AddressError(text, "it is neither a canonical address nor a document's export id (Model:name)")
