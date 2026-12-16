"""The view a `run_view` call means: a stored ViewDoc by name, or one handed in (a package
runs the view it ships without storing it, or over a store holding an older one)."""

from __future__ import annotations

import hashlib
import json
from typing import Any

from sldb.models.notation.view_doc import ViewDoc


def view_of(reading: Any, view: str | ViewDoc | dict[str, Any]) -> tuple[ViewDoc, Any]:
    """`(ViewDoc, mark)`: the mark is what `revision` hashes for the view, the index node of a
    stored one or the content hash of a handed one.

    Raises:
        SLDBDocumentTargetError: A name no ViewDoc answers.
        pydantic.ValidationError: A payload that is not a ViewDoc.
    """
    if isinstance(view, str):
        return reading.view(view)
    given = view if isinstance(view, ViewDoc) else ViewDoc.model_validate(view)
    text = json.dumps(given.model_dump(mode="json"), sort_keys=True, default=list)
    return given, hashlib.sha256(text.encode("utf-8")).hexdigest()
