"""Whether a rule's id names a linked store's document (`rule_reach`)."""

from __future__ import annotations

import re
from typing import Any

_LINKED_ADDRESS = re.compile(r"[^:/\s]+:st/")


def qualified(export_id: Any) -> bool:
    """Whether an id names a linked store's document (`alias:Model:name` or `alias:st/Model/name`,
    also as an anchor `doc:alias:...@...`)."""
    if not isinstance(export_id, str):
        return False
    body = export_id.removeprefix("doc:").split("@", 1)[0].split("#", 1)[0]
    return body.count(":") >= 2 or _LINKED_ADDRESS.match(body) is not None
