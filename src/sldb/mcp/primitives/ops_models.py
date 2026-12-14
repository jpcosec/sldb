"""The model, validation, transition and anchor primitives as methods of `PrimitiveOps` (mixed in by `ops`)."""

from __future__ import annotations

from typing import Any

from . import models


class ModelsOpsMixin:
    """Anchors, models, validation and transitions, over `models`."""

    def anchors_attach(self, request: dict[str, Any]) -> dict[str, Any]:
        """Record an anchor for a ref or selection and write its CodeAnchorDoc."""
        return self._call("anchors_attach", models.anchors_attach, request)

    def anchors_resolve(self, request: dict[str, Any]) -> dict[str, Any]:
        """Resolve anchors by id, document or target; loose is data, not an error."""
        return self._call("anchors_resolve", models.anchors_resolve, request)

    def models_declare(self, request: dict[str, Any]) -> dict[str, Any]:
        """Declare a model from JSON data, or a relation type with `kind: property`."""
        return self._call("models_declare", models.models_declare, request)

    def models_read(self, request: dict[str, Any]) -> dict[str, Any]:
        """Describe one model: shape, fields and template anchors."""
        return self._call("models_read", models.models_read, request)

    def models_remove(self, request: dict[str, Any]) -> dict[str, Any]:
        """Retire a model declaration (needs `confirm`)."""
        return self._call("models_remove", models.models_remove, request)

    def validate(self, request: dict[str, Any]) -> dict[str, Any]:
        """Findings by scope (doc, model, edges, store, roundtrip), each with its explanation."""
        return self._call("validate", models.validate, request)

    def transitions_apply(self, request: dict[str, Any]) -> dict[str, Any]:
        """Take one declared transition of a document."""
        return self._call("transitions_apply", models.transitions_apply, request)
