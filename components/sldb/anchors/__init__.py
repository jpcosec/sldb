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
`parse_anchor_ref` gives the source file and node of a code or text reference."""

from importlib import import_module

# Reexportes perezosos (PEP 562): importar un submodulo de este paquete no arrastra
# los demas, asi un proceso que entra por un brick no cierra ciclos sobre modulos a
# medio inicializar (la fachada sldb.api si los carga, en su orden).

_EXPORTS = {
    "write_anchor": ("sldb.anchors.anchor_docs", "write_anchor"), 
    "parse_anchor_ref": ("sldb.anchors.anchor_ref", "parse_anchor_ref"), 
    "anchor_status": ("sldb.anchors.anchor_status", "anchor_status"), 
    "anchor_coverage": ("sldb.anchors.check_anchors", "anchor_coverage"), 
    "check_anchors": ("sldb.anchors.check_anchors", "check_anchors"), 
    "check_doc_anchors": ("sldb.anchors.check_doc_anchors", "check_doc_anchors"), 
    "record_anchor": ("sldb.anchors.record_anchor", "record_anchor"), 
    "record_anchor_from_selection": ("sldb.anchors.resolve_selection", "record_anchor_from_selection"), 
    "resolve_selection": ("sldb.anchors.resolve_selection", "resolve_selection"), 
    "anchors_covering": ("sldb.anchors.anchors_covering", "anchors_covering"), 
    "anchors_resolve": ("sldb.anchors.resolve_pointers", "anchors_resolve"), 
    "payload_tags": ("sldb.anchors.resolve_pointers", "payload_tags"), 
    "tag_reach": ("sldb.anchors.resolve_pointers", "tag_reach"), 
    "parse_code_ref": ("sldb.models.code_ref", "parse_code_ref"), 
}
__all__ = ['anchor_coverage', 'anchor_status', 'anchors_covering', 'anchors_resolve', 'check_anchors', 'check_doc_anchors', 'parse_anchor_ref', 'parse_code_ref', 'payload_tags', 'record_anchor', 'record_anchor_from_selection', 'resolve_selection', 'tag_reach', 'write_anchor']


def __getattr__(name: str):
    found = _EXPORTS.get(name)
    if found is None:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    module, attr = found
    value = getattr(import_module(module), attr, None)
    if value is None:
        value = getattr(import_module(f"{module}.{attr}"), attr)
    globals()[name] = value
    return value


def __dir__() -> list[str]:
    return sorted([*globals(), *__all__])
