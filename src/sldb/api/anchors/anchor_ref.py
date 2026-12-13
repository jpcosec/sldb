"""One parser for every anchor reference: `code:<path>::<symbol>` or `<path>#<section>`."""

from __future__ import annotations

from sldb.api.anchors.selection_sections import parse_text_ref
from sldb.models.code_ref import parse_code_ref


def parse_anchor_ref(ref: str) -> dict[str, str] | None:
    """`{kind, source, node}` of an anchor reference, or None when `ref` has neither form.

    `kind` is `code` (`code:<path>::<qualified symbol>`) or `text` (`<path>#<section title>`;
    an empty title is the part before the first heading). `source` is the file the caller reads
    before calling `anchor_status`; `node` is the symbol or the section title.
    """
    code = parse_code_ref(ref)
    if code is not None:
        return {"kind": "code", "source": code[0], "node": code[1]}
    text = parse_text_ref(ref)
    if text is not None:
        return {"kind": "text", "source": text[0], "node": text[1]}
    return None
