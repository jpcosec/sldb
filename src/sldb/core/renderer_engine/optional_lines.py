"""Las líneas que el render omite: una con solo un marcador opcional cuyo valor es None."""

from __future__ import annotations

import re
from typing import Any

from sldb.core.handlers.utils import parse_marker


def is_absent_optional_line(line: str, data: dict[str, Any]) -> bool:
    """An optrev marker whose value is None leaves NO trace in the render:
    its whole line is dropped, so the document reads byte-for-byte as if
    the field were never declared (contract: 'It MAY BE ABSENT in the
    document'). Only two shapes qualify: `key: ⸢optrev•key⸥` or
    `⸢optrev•key⸥` alone on the line (leading whitespace allowed).

    A line that SHARES its content with anything else -- a table row of
    cells, a list bullet, preceding text, another marker -- is never
    dropped; there the marker is replaced with the empty string (today's
    behavior) because deleting the line would corrupt the surrounding
    structure (a table would lose a column, a list item would vanish).
    An empty list/dict VALUE (`[]`/`{}`) is not None, so it still renders
    (as an empty table or empty mapping); only a None value means absent.

    kind == 'render' markers are NOT optional-extractable fields: they
    keep their historical empty-string behavior and are never the reason
    a line is omitted.
    """
    m = re.match(r"^\s*(?:[A-Za-z0-9_-]+\s*:\s*)?⸢([^⸥]+)⸥\s*$", line)
    if not m:
        return False
    marker = parse_marker(m.group(1))
    if not marker.is_optional:
        return False
    return data.get(marker.name) is None
