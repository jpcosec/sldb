"""Code anchors (docs/architecture/code-anchoring.md): record what a symbol looks like, check
every anchor of a store against the code now, reconnect what moved by name. Document anchors
(anchoring.md §6): `check_doc_anchors` reports the ones whose target moved or is gone.

`record_anchor` reads one symbol; `check_anchors` only reads unless asked to `record` the
reconnections (owner's decision 3); `write_anchor` writes the anchor document a recorded block
becomes. States are `sldb.models.anchor_state.AnchorState`.
"""

from sldb.api.anchors.anchor_docs import write_anchor
from sldb.api.anchors.check_anchors import anchor_coverage, check_anchors
from sldb.api.anchors.check_doc_anchors import check_doc_anchors
from sldb.api.anchors.record_anchor import record_anchor
from sldb.api.anchors.resolve_pointers import anchors_resolve

__all__ = ["anchor_coverage", "anchors_resolve", "check_anchors", "check_doc_anchors", "record_anchor", "write_anchor"]
