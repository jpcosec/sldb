"""`edges show` with something that names no node: said, with the documents it may have meant.

A document's name (`pill-008-x`) is not a node id; the index answered `[]`, the same as for a
real node with no edges, so a caller could not tell a typo from an isolated document.
"""

from __future__ import annotations

from typing import Any
from sldb.store.edge_index.node_id_parts import export_of, is_document



def unknown_node_message(args: Any) -> str | None:
    """None when `args.node` is a node of the index; else the error, naming candidates."""
    from sldb.api import load_edge_index

    index = load_edge_index(args.store, not args.local, args.exclude_tag)
    if index.node(args.node) is not None:
        return None
    named = sorted(export_of(n) for n in index.nodes if is_document(n) and export_of(n).endswith(f":{args.node}"))
    hint = f" Did you mean {', '.join(named)}?" if named else " A document is named by its export id (`Model:name`), any other node by its id (`st/Model`, `se/tag`...)."
    return f"No node '{args.node}' in the edge index.{hint}"
