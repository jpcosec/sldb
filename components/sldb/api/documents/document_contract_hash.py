"""The contract hash of one document's Markdown under its model."""

from __future__ import annotations

from typing import Any

from sldb.store.graph.language.contract_hash import contract_hash
from sldb.store.hashing import hash_fields_with_map


def document_contract_hash(model_type: Any, markdown: str) -> str:
    """`contract_hash(model_type, field_hashes)` with the field hashes taken from `markdown` in one extraction."""
    _, field_hashes = hash_fields_with_map(model_type, markdown)
    return contract_hash(model_type, field_hashes)
