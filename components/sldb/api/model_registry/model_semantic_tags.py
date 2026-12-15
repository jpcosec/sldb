"""The semantic tags a model declares, flattened across its bases."""

from __future__ import annotations

from sldb.store.semantic_tags import flatten_model_semantics


def model_semantic_tags(model_type: type) -> list[str]:
    """The model's semantic tags: `flatten_model_semantics(model_type)`."""
    return flatten_model_semantics(model_type)
