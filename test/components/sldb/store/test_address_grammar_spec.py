"""Specification of the address grammar in docs/addressability_model.md.

One case per example in the document: parsing an example, printing it and
parsing the printed form gives the same address. The cases stay xfail until
the parser exists (AD02).
"""

from __future__ import annotations

import pytest

try:
    from sldb.store.address import AddressError, format_address, parse_address
    from sldb.store.address import normalize_legacy
except ImportError:  # AD02 has not landed: every case below is the contract
    AddressError = ValueError  # type: ignore[assignment,misc]
    format_address = parse_address = normalize_legacy = None  # type: ignore[assignment]

pytestmark = pytest.mark.xfail(strict=True, reason="AD02: the address parser does not exist yet")

CANONICAL = [
    "st", "b:st", "st/Book", "b:st/Book", "st/Book/@title", "st/Book/my-book",
    "st/Book/my-book/title", "st/Book/my-book/rows/2/status",
    "b:st/Book/my-book/title", "st/Book/my-book#overview/roadmap",
    "se/type.knowledge.anchor", "b:se/type.note", "se",
    "st/Book+", "st/Book+/my-book", "st/Book/chapter-*", "st/Book/*/title",
    "se/type.*", "se/type.**",
]

LEGACY = [
    ("st.{Book}.my-book.title", "st/Book/my-book/title"),
    ("st.{Book}.my-book.rows.2.status", "st/Book/my-book/rows/2/status"),
    ("st.{Book}.my-book", "st/Book/my-book"),
    ("st.{Book}", "st/Book"),
    ("st.{Book+}", "st/Book+"),
    ("b:st.{Book}.my-book.title", "b:st/Book/my-book/title"),
    ("docs/Book/my-book/title", "st/Book/my-book/title"),
    ("docs/Book/my-book/rows/2/status", "st/Book/my-book/rows/2/status"),
    ("Book:my-book", "st/Book/my-book"),
    ("sldb://model/Book", "st/Book"),
    ("sldb://document/Book:my-book", "st/Book/my-book"),
    ("sldb://document/b:Book:my-book", "b:st/Book/my-book"),
    ("sldb://field/Book.title", "st/Book/@title"),
    ("sldb://section/Book:my-book#overview/roadmap", "st/Book/my-book#overview/roadmap"),
    ("sldb://semantic_tag/type.knowledge.anchor", "se/type.knowledge.anchor"),
    ("sldb://store", "st"),
    ("se.type.knowledge.anchor", "se/type.knowledge.anchor"),
    ("gse.type.note", "se/type.note"),
]

MALFORMED = ["", "st/", "st//my-book", "st/Book/", "st/Book/@", "se/", "st/Book/my-book#", ":st/Book"]


def _parse(text: str):
    assert parse_address is not None, "sldb.store.address does not exist yet"
    return parse_address(text)


@pytest.mark.parametrize("example", CANONICAL)
def test_a_canonical_example_parses_prints_and_reparses_the_same(example: str) -> None:
    address = _parse(example)
    assert format_address(address) == example
    assert _parse(format_address(address)) == address


@pytest.mark.parametrize(("old", "canonical"), LEGACY)
def test_an_old_spelling_normalises_to_its_canonical_form(old: str, canonical: str) -> None:
    assert normalize_legacy is not None
    assert format_address(normalize_legacy(old)) == canonical
    assert normalize_legacy(old) == _parse(canonical)


@pytest.mark.parametrize("example", MALFORMED)
def test_a_malformed_address_is_an_error_that_names_it(example: str) -> None:
    with pytest.raises(AddressError) as caught:
        _parse(example)
    assert repr(example) in str(caught.value) or example in str(caught.value)


def test_the_local_store_prefix_is_accepted_and_dropped_when_printed() -> None:
    assert format_address(_parse("local:st/Book")) == "st/Book"
