"""Code anchors (docs/architecture/code-anchoring.md): record what a symbol looks like, check
every anchor of a store against the code now, reconnect what moved by name. Document anchors
(anchoring.md §6): `check_doc_anchors` reports the ones whose target moved or is gone.

`record_anchor` reads one symbol; `check_anchors` only reads unless asked to `record` the
reconnections (owner's decision 3); `write_anchor` writes the anchor document a recorded block
becomes. States are `sldb.models.anchor_state.AnchorState`.

For a consumer that opens files only after its own guards: `anchors_covering` reads the
anchors covering a document from the store index, without opening bodies; `anchor_status`
gives one anchor's state from its payload and source text the caller already read;
`payload_tags`, `tag_reach` and `parse_code_ref` are the tag and reference helpers.
"""

from sldb.api.anchors.anchor_docs import write_anchor
from sldb.api.anchors.check_anchors import anchor_coverage, anchor_status, check_anchors
from sldb.api.anchors.check_doc_anchors import check_doc_anchors
from sldb.api.anchors.record_anchor import record_anchor
from sldb.api.anchors.resolve_pointers import anchors_covering, anchors_resolve, payload_tags, tag_reach
from sldb.models.code_ref import parse_code_ref

__all__ = ["anchor_coverage", "anchor_status", "anchors_covering", "anchors_resolve", "check_anchors", "check_doc_anchors", "parse_code_ref", "payload_tags", "record_anchor", "tag_reach", "write_anchor"]
