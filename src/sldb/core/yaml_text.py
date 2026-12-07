"""`yaml.safe_load` of a text, parsed once while it is among the last ones parsed: one write
reads the same front matter several times (the provenance block, the extraction, the keys
check). Each caller gets its own copy, so editing what it got never edits what is kept."""

from __future__ import annotations

import copy
from collections import OrderedDict
from typing import Any

import yaml

_PARSED: "OrderedDict[str, Any]" = OrderedDict()
_MAX = 256


def safe_load_text(text: str) -> Any:
    """`yaml.safe_load(text)`; raises as it does."""
    if text in _PARSED:
        _PARSED.move_to_end(text)
        return copy.deepcopy(_PARSED[text])
    data = _PARSED[text] = yaml.safe_load(text)
    if len(_PARSED) > _MAX:
        _PARSED.popitem(last=False)
    return copy.deepcopy(data)
