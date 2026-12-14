"""SubscriptionDoc: a declared interest in the store's write-event stream.

Generic phase 2 of docs/architecture/write-event-stream.md: the subscription
names itself (`name`), who listens (`listener`, an opaque identifier the
consumer owns; sldb does not know agents), which documents it is about (the
views' selector: `model` plus the `where` grammar of `sldb find --where`,
empty on either side meaning "all") and which event types it takes
(`event_types`, action names; empty meaning all). It is a plain document: it
can be versioned with the store and read back by `sldb.api.events(...,
suscripcion=<name>)`, and it never rejects a write — filtering the derived
stream is all it does.
"""

from __future__ import annotations

from pydantic import Field, field_validator

from sldb.core.rules_language.predicate_parser import parse_predicate
from sldb.models.structured_doc import StructuredNLDoc

EVENT_TYPES = ("create", "update", "delete", "move", "write")
_TYPE_PREFIX = "sldb.document."


class SubscriptionDoc(StructuredNLDoc):
    """Declares that `listener` wants the write events of `model` documents
    (every model when empty) whose event `action` is in `event_types` (every
    action when empty) and that satisfy `where`."""

    __semantics__ = {"type": ["subscription"]}
    __template__ = """---
name: ⸢rev•name⸥
model: ⸢rev•model⸥
where: ⸢rev•where⸥
event_types: ⸢rev,list•event_types⸥
listener: ⸢rev•listener⸥
---

# ⸢rev•title⸥
""".strip()

    title: str = Field(description="Subscription title shown as the H1 heading.")
    name: str = Field(description="Name of the subscription; the document is `SubscriptionDoc:<name>`.")
    model: str = Field(
        default="",
        description="Model the events are about, by exact name; empty means every model. The views' selector model.",
    )
    where: str = Field(
        default="",
        description="Predicate in the `sldb find --where` grammar, evaluated on each event's document (current payload merged under the event data, so `action` is readable too); empty always holds.",
    )
    event_types: list[str] = Field(
        default_factory=list,
        description="Event types taken, as action names (`create`, `update`, `delete`, `move`, `write`) or full `sldb.document.<action>` types; empty means every type.",
    )
    listener: str = Field(
        default="",
        description="Opaque identifier of who listens, owned by the consumer (sldb neither knows nor routes to it); empty when nobody in particular.",
    )

    @field_validator("where")
    @classmethod
    def _parses(cls, value: str) -> str:
        if value:
            parse_predicate(value)
        return value

    @field_validator("event_types", mode="before")
    @classmethod
    def _event_type_names(cls, value) -> list[str]:
        if value is None:
            return []
        names = []
        for entry in value:
            name = str(entry).removeprefix(_TYPE_PREFIX)
            if name not in EVENT_TYPES:
                raise ValueError(f"event type {entry!r} must be one of {list(EVENT_TYPES)} or a full sldb.document.<type>")
            names.append(name)
        return names
