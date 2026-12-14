"""The document handed to an `item_renderer` of `export_static_site`.

It is the document's payload as a mapping (its fields by key, plus `export_id`, `model` and
`name`), and the same fields as attributes (`payload`, `export_id`, `model`, `model_name`,
`name`, and any payload field by attribute). The caller owns the rendering: sldb embeds the
returned HTML/SVG verbatim and never depends on a diagram renderer itself.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

ItemRenderer = Callable[[Any], "str | None"]


class ItemDocument(dict):
    """One exported document for a per-item renderer: payload mapping plus identity."""

    def __init__(self, payload: dict[str, Any], export_id: str, model: str, name: str) -> None:
        super().__init__(payload)
        self.setdefault("export_id", export_id)
        self.setdefault("model", model)
        self.setdefault("name", name)
        self.payload: dict[str, Any] = dict(payload)
        self.export_id, self.model, self.model_name, self.name = export_id, model, model, name

    def __getattr__(self, key: str) -> Any:
        try:
            return self.payload[key]
        except KeyError:
            raise AttributeError(key) from None
