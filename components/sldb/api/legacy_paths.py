"""Old module paths under `sldb.api`, kept importable after the Polylith split.

Before 2026-12-15 the operations lived in subpackages of `sldb.api` (`sldb.api.documents.x`,
`sldb.api.edges.y`...). They now live in their own components (`sldb.stores`, `sldb.edges`,
`sldb.views`, `sldb.anchors`). Consumers still import some of those old paths, so this finder
resolves each old name to the module that now holds it: the very same module object, so a
monkeypatch on either name is seen by both. New code imports `sldb.api` or the owning module;
these aliases go away once deskops, specIR and graph_ui stop using them.
"""

from __future__ import annotations

import importlib.abc
import importlib.machinery
import sys

from sldb.api.legacy_alias_loader import AliasLoader

PACKAGE_MOVES = {
    "sldb.api.anchors": "sldb.anchors",
    "sldb.api.code": "sldb.anchors.code",
    "sldb.api.corpus": "sldb.stores.corpus",
    "sldb.api.documents": "sldb.stores.documents",
    "sldb.api.edges": "sldb.edges",
    "sldb.api.graph": "sldb.edges.graph",
    "sldb.api.matching": "sldb.stores.tags.matching",
    "sldb.api.model_create": "sldb.stores.schema.model_create",
    "sldb.api.model_drafts": "sldb.stores.schema.model_drafts",
    "sldb.api.model_registry": "sldb.stores.schema.model_registry",
    "sldb.api.notations": "sldb.views.notations",
    "sldb.api.packages": "sldb.stores.packages",
    "sldb.api.records": "sldb.stores.documents.records",
    "sldb.api.rules": "sldb.stores.rules",
    "sldb.api.schema": "sldb.stores.schema",
    "sldb.api.segments": "sldb.anchors.segments",
    "sldb.api.semantic": "sldb.stores.tags.semantic",
    "sldb.api.stores": "sldb.stores",
    "sldb.api.tags": "sldb.stores.tags",
    "sldb.api.views": "sldb.views",
}
MODULE_MOVES = {
    "sldb.api.anchors.check_doc_anchors": "sldb.stores.check_doc_anchors",
    "sldb.api.actor": "sldb.stores.documents.actor",
    "sldb.api.edges.builtin_relation_writes": "sldb.stores.builtin_relation_writes",
    "sldb.api.edges.edge_reading": "sldb.stores.edge_reading",
    "sldb.api.edges.init_relations": "sldb.stores.init_relations",
    "sldb.api.edges.project_graph.declared_file_targets": "sldb.stores.project_graph.declared_file_targets",
    "sldb.api.edges.project_graph.document_surface": "sldb.stores.project_graph.document_surface",
    "sldb.api.edges.project_graph.file_exclusions": "sldb.stores.project_graph.file_exclusions",
    "sldb.api.edges.project_graph.file_rule": "sldb.stores.project_graph.file_rule",
    "sldb.api.edges.project_graph.line_mentions": "sldb.stores.project_graph.line_mentions",
    "sldb.api.edges.project_graph.mention_pattern": "sldb.stores.project_graph.mention_pattern",
    "sldb.api.edges.project_graph.missing_target_kind": "sldb.stores.project_graph.missing_target_kind",
    "sldb.api.edges.project_graph.path_text": "sldb.stores.project_graph.path_text",
    "sldb.api.edges.project_graph.project_graph_config": "sldb.stores.project_graph.project_graph_config",
    "sldb.api.edges.project_graph.project_graph_config_mapping": "sldb.stores.project_graph.project_graph_config_mapping",
    "sldb.api.edges.project_graph.reference_field": "sldb.stores.project_graph.reference_field",
    "sldb.api.edges.project_graph.section_mentions": "sldb.stores.project_graph.section_mentions",
    "sldb.api.edges.rebuild_edges": "sldb.stores.rebuild_edges",
    "sldb.api.edges.relation_models": "sldb.stores.relation_models",
    "sldb.api.edges.relations_init_report": "sldb.stores.relations_init_report",
    "sldb.api.edges.state_machine": "sldb.stores.state_machine",
    "sldb.api.notations.spec_element": "sldb.stores.spec_element",
    "sldb.api.notations.spec_refs": "sldb.stores.spec_refs",
    "sldb.api.notations.spec_sync_constants": "sldb.stores.spec_sync_constants",
}


def current_name(old: str) -> str | None:
    """The module that now holds the old `sldb.api...` name, or None if it never moved."""
    if old in MODULE_MOVES:
        return MODULE_MOVES[old]
    prefixes = [p for p in PACKAGE_MOVES if old == p or old.startswith(p + ".")]
    if not prefixes:
        return None
    prefix = max(prefixes, key=len)
    return PACKAGE_MOVES[prefix] + old[len(prefix):]


class LegacyApiFinder(importlib.abc.MetaPathFinder):
    """Resolve an old `sldb.api` module path to its current module."""

    def find_spec(self, fullname, path=None, target=None):  # noqa: ANN001 - importlib protocol
        current = current_name(fullname)
        if current is None:
            return None
        return importlib.machinery.ModuleSpec(fullname, AliasLoader(current))


def install() -> None:
    """Register the finder once, ahead of the path finders."""
    if not any(isinstance(f, LegacyApiFinder) for f in sys.meta_path):
        sys.meta_path.insert(0, LegacyApiFinder())
