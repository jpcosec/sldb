"""A model's `__hooks__`, read and checked (docs/spec/abiertos/hooks.md): declaring a type of
document declares its hooks.

    __hooks__ = [{"name": "triage", "on": ["create"], "when": 'kind = "unclear"',
                  "run": "deskops triage {subject}"}]

`on` is what fires it: `create`, `update`, `delete` or `move` (one or a list); `when` (optional)
is a rules-language predicate on the document's payload; `run` is the effect, opaque to sldb:
whoever runs the hook reads it (`{subject}`, `{model}` and `{name}` are filled). sldb never
runs a hook: `sldb.api.hooks_due` says which ones the store's events fire.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

TRIGGERS = ("create", "update", "delete", "move")
_KEYS = {"name", "on", "when", "run"}


@dataclass(frozen=True)
class ModelHook:
    """One declared hook, checked."""

    name: str
    on: tuple[str, ...]
    run: str
    when: str = ""


def hooks_of(model_type: Any | None) -> list[ModelHook]:
    """The class's `__hooks__`, checked; empty when it declares none.

    Raises:
        ValueError: A hook that is not a mapping of the keys `name`, `on`, `when`, `run`, lacks
            `name`, `on` or `run`, or names a trigger outside `create|update|delete|move`.
    """
    declared = getattr(model_type, "__hooks__", None) if model_type is not None else None
    return [_hook(getattr(model_type, "__name__", "?"), item) for item in declared or []]


def _hook(model: str, item: Any) -> ModelHook:
    if not isinstance(item, dict) or set(item) - _KEYS or not item.get("name") or not item.get("on") or not item.get("run"):
        raise ValueError(f"{model}.__hooks__: each hook is a mapping with 'name', 'on', 'run' and optionally 'when'; got {item!r}")
    on = tuple([item["on"]] if isinstance(item["on"], str) else item["on"])
    if set(on) - set(TRIGGERS):
        raise ValueError(f"{model}.__hooks__ {item['name']!r}: 'on' takes {list(TRIGGERS)}; got {list(on)}")
    return ModelHook(str(item["name"]), on, str(item["run"]), str(item.get("when") or ""))
