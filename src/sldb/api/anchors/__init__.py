"""Code anchors (docs/architecture/code-anchoring.md): record what a symbol looks like, check
every anchor of a store against the code now, reconnect what moved by name. Document anchors
(anchoring.md §6): `check_doc_anchors` reports the ones whose target moved or is gone.

`record_anchor` reads one symbol; `check_anchors` only reads unless asked to `record` the
reconnections (owner's decision 3); `write_anchor` writes the anchor document a recorded block
becomes. `resolve_selection` resolves a file-and-range selection to the innermost node
containing it (code symbol or Markdown section) with its containers and exact quote;
`record_anchor_from_selection` anchors on that node, keeping the quote and its W3C
Web Annotation in the block. States are `sldb.models.anchor_state.AnchorState`.

For a consumer that opens files only after its own guards: `anchors_covering` reads the
anchors covering a document from the store index, without opening bodies; `anchor_status`
gives one anchor's state from its payload and source text the caller already read;
`payload_tags`, `tag_reach` and `parse_code_ref` are the tag and reference helpers;
`parse_anchor_ref` gives the source file and node of a code or text reference.
"""

from sldb.api.anchors.anchor_docs import write_anchor
from sldb.api.anchors.anchor_ref import parse_anchor_ref
from sldb.api.anchors.anchor_status import anchor_status
from sldb.api.anchors.check_anchors import anchor_coverage, check_anchors
from sldb.api.anchors.check_doc_anchors import check_doc_anchors
from sldb.api.anchors.record_anchor import record_anchor
from sldb.api.anchors.resolve_selection import record_anchor_from_selection, resolve_selection
from sldb.api.anchors.anchors_covering import anchors_covering
from sldb.api.anchors.resolve_pointers import anchors_resolve, payload_tags, tag_reach
from sldb.models.code_ref import parse_code_ref

__all__ = ["anchor_coverage", "anchor_status", "anchors_covering", "anchors_resolve", "check_anchors", "check_doc_anchors", "parse_anchor_ref", "parse_code_ref", "payload_tags", "record_anchor", "record_anchor_from_selection", "resolve_selection", "tag_reach", "write_anchor"]
