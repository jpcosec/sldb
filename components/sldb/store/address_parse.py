"""Parsing the canonical address grammar of docs/addressability_model.md."""

from __future__ import annotations

import re

from sldb.store.address import Address
from sldb.store.address_error import AddressError

_NAME = re.compile(r"^[A-Za-z_][A-Za-z0-9_-]*$")
_STORE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]*$")


def parse_address(text: str) -> Address:
    """Parse one canonical address; a legacy spelling is an error here (see normalize_legacy)."""
    if not isinstance(text, str) or not text.strip():
        raise AddressError(text, "it is empty")
    store, body = _split_store(text)
    return _parse_semantic(store, body, text) if body == "se" or body.startswith("se/") else _parse_structural(store, body, text)


def _split_store(text: str) -> tuple[str | None, str]:
    if ":" not in text:
        return None, text
    name, _, body = text.partition(":")
    if not name or not _STORE.match(name):
        raise AddressError(text, "the store prefix is empty or not a store name")
    return (None if name == "local" else name), body


def _parse_structural(store: str | None, body: str, raw: str) -> Address:
    if body == "st":
        return Address(store=store)
    if not body.startswith("st/"):
        raise AddressError(raw, "it does not start with st/ or se/")
    head, hash_mark, section = body[3:].partition("#")
    parts = head.split("/")
    model, family = _model_segment(parts[0], raw)
    return _structural_tail(store, model, family, parts[1:], _section(section, hash_mark, raw), raw)


def _model_segment(segment: str, raw: str) -> tuple[str, bool]:
    family = segment.endswith("+")
    name = segment[:-1] if family else segment
    if not _NAME.match(name):
        raise AddressError(raw, f"the model segment {segment!r} is empty or not a model name")
    return name, family


def _section(section: str, hash_mark: str, raw: str) -> str | None:
    if not hash_mark:
        return None
    if not section or "#" in section or any(not part for part in section.split("/")):
        raise AddressError(raw, "the section is empty or has an empty segment")
    return section


def _structural_tail(store, model, family, rest, section, raw) -> Address:
    if not rest:
        _refuse_section_without_document(section, raw)
        return Address(store=store, model=model, family=family)
    if rest[0].startswith("@"):
        return _model_field(store, model, family, rest, section, raw)
    document = _segment(rest[0], raw, "document")
    return Address(store=store, model=model, family=family, document=document, field_path=_field_path(rest[1:], section, raw), section=section)


def _refuse_section_without_document(section, raw) -> None:
    if section is not None:
        raise AddressError(raw, "a section address names a document first")


def _model_field(store, model, family, rest, section, raw) -> Address:
    if len(rest) != 1 or section is not None:
        raise AddressError(raw, "a field of a model stands alone, with no document or section")
    name = _segment(rest[0][1:], raw, "model field")
    if not _NAME.match(name):
        raise AddressError(raw, f"the model field {name!r} is not a field name")
    return Address(store=store, model=model, family=family, model_field=name)


def _field_path(parts, section, raw) -> tuple[str, ...]:
    if section is not None and parts:
        raise AddressError(raw, "a section address carries no value path")
    return tuple(_segment(part, raw, "field") for part in parts)


def _segment(segment: str, raw: str, what: str) -> str:
    if not segment or segment.strip() != segment or any(char in segment for char in " \t#@:"):
        raise AddressError(raw, f"the {what} segment {segment!r} is empty or holds a reserved character")
    return segment


def _parse_semantic(store: str | None, body: str, raw: str) -> Address:
    if body == "se":
        return Address(store=store, space="se")
    tag = body[3:]
    if any(not part for part in tag.split(".")) or any(char in tag for char in " \t#@:"):
        raise AddressError(raw, "the tag is empty, has an empty segment or holds a reserved character")
    return Address(store=store, space="se", tag=tag)
