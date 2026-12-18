"""Specification of the address grammar in docs/addressability_model.md.

One case per example in the document: parsing an example, printing it and
parsing the printed form gives the same address.
"""

from __future__ import annotations

import re

import pytest

from sldb.store.address_error import AddressError
from sldb.store.address_format import format_address
from sldb.store.address_legacy import normalize_legacy
from sldb.store.address_parse import parse_address
from sldb.store.address_retired import migrated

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
    return parse_address(text)


@pytest.mark.parametrize("example", CANONICAL)
def test_a_canonical_example_parses_prints_and_reparses_the_same(example: str) -> None:
    address = _parse(example)
    assert format_address(address) == example
    assert _parse(format_address(address)) == address


@pytest.mark.parametrize(("old", "canonical"), LEGACY)
def test_an_old_spelling_is_refused_naming_its_canonical_form_and_still_migrates(old: str, canonical: str) -> None:
    with pytest.raises(AddressError, match=f"retired \\(AD09\\); write {re.escape(canonical)}"):
        normalize_legacy(old)
    assert migrated(old) == _parse(canonical)


def test_an_export_id_is_still_a_document_address() -> None:
    assert format_address(normalize_legacy("Book:my-book")) == "st/Book/my-book"


@pytest.mark.parametrize("example", MALFORMED)
def test_a_malformed_address_is_an_error_that_names_it(example: str) -> None:
    with pytest.raises(AddressError) as caught:
        _parse(example)
    assert repr(example) in str(caught.value) or example in str(caught.value)


def test_the_local_store_prefix_is_accepted_and_dropped_when_printed() -> None:
    assert format_address(_parse("local:st/Book")) == "st/Book"
