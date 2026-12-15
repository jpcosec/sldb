"""Where one entry of a block YAML list sits in the text: from its `-` (the line above when the
dash stands alone) to its last scalar, capped at the next entry or the end of the list."""

from __future__ import annotations

import yaml


def model_entry_spans(lines: list[str], items: list, matches: list, section_end: int) -> list[tuple[int, int]]:
    """The `[start, end)` line span of each matched entry: from its `-` (the line above when the
    dash stands alone) to its last scalar, capped at the next entry or the end of `models`
    (a trailing block scalar's end mark can point at the next entry's first line)."""
    starts = [entry_start(lines, item) for item in items]
    spans = []
    for item in matches:
        index = items.index(item)
        end = min(last_line(item) + 1, starts[index + 1] if index + 1 < len(starts) else section_end)
        spans.append((starts[index], max(end, starts[index] + 1)))
    return spans


def entry_start(lines: list[str], item) -> int:
    start = item.start_mark.line
    if start > 0 and lines[start - 1].split("#", 1)[0].strip() == "-":
        return start - 1
    return start


def last_line(node) -> int:
    """The last line a node of the entry touches: every descendant's start, and a scalar's end."""
    last = node.start_mark.line
    if isinstance(node, yaml.ScalarNode):
        last = max(last, node.end_mark.line)
    elif isinstance(node, yaml.MappingNode):
        for key, value in node.value:
            last = max(last, last_line(key), last_line(value))
    elif isinstance(node, yaml.SequenceNode):
        for child in node.value:
            last = max(last, last_line(child))
    return last
