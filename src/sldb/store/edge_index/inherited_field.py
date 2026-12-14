"""One field a document inherits from the documents it names (`__inherits__`)."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class InheritedField:
    name: str
    mode: str
    when: str | None
