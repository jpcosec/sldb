"""`NodeFields`: payload fields that name a node of the component spec."""

from __future__ import annotations

from typing import NamedTuple


class NodeFields(NamedTuple):
    """Payload fields that name a node: with `payloads` (node id -> document payload), the label
    and kind come from `label` and `kind`, and documents sharing a `group` value (a field or
    `tag:<namespace>`) nest in one container node. What is missing falls back to id and model."""

    payloads: dict = {}
    label: str | None = None
    kind: str | None = None
    group: str | None = None
