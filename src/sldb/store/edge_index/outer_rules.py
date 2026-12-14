"""What composing applies from outer axes, handed in by `compose` as `OuterRules`."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable


@dataclass(frozen=True)
class OuterRules:
    """What composing applies from outer axes, as `compose` hands it in: `qualify`
    (`federation.qualify`), `composes` (`composition_targets.composition_resolved`), and of
    `doc_anchor_states` its `SUFFIX`, `field_states`, `nodes_current`, `store_classes`,
    `class_key` and `anchor_fields`."""

    qualify: Callable
    composes: Callable
    suffix: str
    field_states: Callable
    nodes_current: Callable
    store_classes: Callable
    class_key: Callable
    anchor_fields: Callable
