"""Approximate matching: the embedder port, the difflib fallback, and the document index.

Also the matching of atoms with diagram elements (migrated from `spec2viz.deskops`): explicit
`atoms:`/`refs:` per element, keys and aliases, the tag filter, the coverage per view and the
fuzzy ranking of atoms through `DocumentIndex.rank`."""

from importlib import import_module

# Reexportes perezosos (PEP 562): importar un submodulo de este paquete no arrastra
# los demas, asi un proceso que entra por un brick no cierra ciclos sobre modulos a
# medio inicializar (la fachada sldb.api si los carga, en su orden).

_EXPORTS = {
    "DifflibMatcher": ("sldb.tags.matching.difflib_matcher", "DifflibMatcher"), 
    "normalize": ("sldb.tags.matching.difflib_matcher", "normalize"), 
    "DocumentIndex": ("sldb.tags.matching.document_index", "DocumentIndex"), 
    "Embedder": ("sldb.tags.matching.embedder_protocol", "Embedder"), 
    "Matcher": ("sldb.tags.matching.matcher", "Matcher"), 
    "cosine": ("sldb.tags.matching.matcher", "cosine"), 
    "alias_candidates": ("sldb.tags.matching.atom_keys", "alias_candidates"), 
    "label_key": ("sldb.tags.matching.atom_keys", "label_key"), 
    "normalize_key": ("sldb.tags.matching.atom_keys", "normalize_key"), 
    "atoms_from_documents": ("sldb.tags.matching.atom_payload", "atoms_from_documents"), 
    "merge_atom": ("sldb.tags.matching.atom_payload", "merge_atom"), 
    "parse_atoms": ("sldb.tags.matching.atom_payload", "parse_atoms"), 
    "atom_index_items": ("sldb.tags.matching.atom_ranking", "atom_index_items"), 
    "rank_atoms": ("sldb.tags.matching.atom_ranking", "rank_atoms"), 
    "filter_atoms_payload": ("sldb.tags.matching.atom_tags", "filter_atoms_payload"), 
    "tag_matches": ("sldb.tags.matching.atom_tags", "tag_matches"), 
    "build_atoms_by_view": ("sldb.tags.matching.atoms_by_view", "build_atoms_by_view"), 
    "raw_atoms_by_view": ("sldb.tags.matching.atoms_by_view", "raw_atoms_by_view"), 
    "build_coverage_by_view": ("sldb.tags.matching.coverage", "build_coverage_by_view"), 
    "discover_snapshot_path": ("sldb.tags.matching.coverage", "discover_snapshot_path"), 
    "atom_index": ("sldb.tags.matching.explicit_atoms", "atom_index"), 
    "build_explicit_atoms": ("sldb.tags.matching.explicit_atoms", "build_explicit_atoms"), 
    "attach_atom_edges": ("sldb.tags.matching.explicit_refs", "attach_atom_edges"), 
    "build_explicit_refs": ("sldb.tags.matching.explicit_refs", "build_explicit_refs"), 
    "SpecView": ("sldb.tags.matching.spec_view", "SpecView"), 
    "collect_explicit_atoms": ("sldb.tags.matching.spec_view_elements", "collect_explicit_atoms"), 
    "collect_explicit_refs": ("sldb.tags.matching.spec_view_elements", "collect_explicit_refs"), 
    "spec_view_elements": ("sldb.tags.matching.spec_view_elements", "spec_view_elements"), 
    "ref_payload": ("sldb.tags.matching.store_documents", "ref_payload"), 
    "resolve_ref": ("sldb.tags.matching.store_documents", "resolve_ref"), 
    "store_documents": ("sldb.tags.matching.store_documents", "store_documents"), 
    "STRUCTURAL_RELATIONS": ("sldb.tags.matching.store_edges", "STRUCTURAL_RELATIONS"), 
    "edges_of": ("sldb.tags.matching.store_edges", "edges_of"), 
    "StoreReader": ("sldb.tags.matching.store_reader", "StoreReader"), 
    "UnknownAtomError": ("sldb.tags.matching.unknown_atom_error", "UnknownAtomError"), 
}
__all__ = ['DifflibMatcher', 'DocumentIndex', 'Embedder', 'Matcher', 'cosine', 'normalize', 'alias_candidates', 'label_key', 'normalize_key', 'atoms_from_documents', 'merge_atom', 'parse_atoms', 'atom_index_items', 'rank_atoms', 'filter_atoms_payload', 'tag_matches', 'build_atoms_by_view', 'raw_atoms_by_view', 'build_coverage_by_view', 'discover_snapshot_path', 'atom_index', 'build_explicit_atoms', 'attach_atom_edges', 'build_explicit_refs', 'SpecView', 'collect_explicit_atoms', 'collect_explicit_refs', 'spec_view_elements', 'ref_payload', 'resolve_ref', 'store_documents', 'STRUCTURAL_RELATIONS', 'edges_of', 'StoreReader', 'UnknownAtomError']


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
