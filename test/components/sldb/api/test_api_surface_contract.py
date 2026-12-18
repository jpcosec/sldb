"""Contrato de la fachada `sldb.api` al partirla en componentes por dominio.

El conjunto de nombres de `__all__` es el de la base `origin/ember/int-stack`
(f316c5f21, con `validate_document` y `extract_template_payload`), más los
nombres públicos sumados después, cada uno el mismo objeto que en su módulo
dueño: ningún consumidor cambia su import aunque los módulos internos pasen de
`sldb.api.<dominio>.*` a `sldb.<dominio>.*`.
"""

from __future__ import annotations

import sldb.api as api

EXPECTED_ALL = frozenset({
    "AmbiguousDocument", "AmbiguousSelectionError", "BatchReport",
    "CompositionPiece", "CompositionSpec", "ConflictError", "Corpus",
    "CorpusEntry", "DeclaredStore", "DocRefStatus", "DocumentHashes",
    "DocumentReference", "DocumentSegments", "DraftDocumentCheck",
    "DraftValidationReport", "EdgeCheckReport", "EdgeIndex", "EdgeNodeRecord",
    "EdgeRejection", "EdgeRebuildReport", "EdgeRecord", "FieldDecl",
    "FieldDescription", "FieldEntry", "FieldHit", "FieldProjection",
    "FieldSegment", "GlyphDoc", "Hit", "IndexProjection", "InvalidDocument",
    "LinkedStore", "LinkDoc", "LiteralSegment", "ModelCheck",
    "ModelDeclaration", "ModelDescription", "ModelDocumentSummary",
    "ModelDraft", "ModelFieldSummary", "ModelRegistration", "ModelSource",
    "NotationDoc", "NothingToUndo", "PackageDeclaration", "PackageInstallReport",
    "PackageModel", "PaletteDoc", "ProjectGraph", "ProjectGraphConfig",
    "Referrer", "RegisteredModel", "RelationsInitReport", "RelationDoc",
    "RelationTypeDoc", "RewriteReport", "RollbackError", "RuntimeDocuments",
    "SLDBDocumentTargetError", "SLDBError", "SLDBModelError", "SLDBRuleViolationError", "SLDBStoreError",
    "SLDBStoreNotFoundError", "SLDBStoreNotPreparedError", "SLDBValidationError",
    "ScaffoldReport", "Seed", "Segment", "Selector", "SourceRef",
    "SpecDoc", "SpecNodeDoc", "StaticSitePage", "StaticSiteReport",
    "StoreDeclaration", "StoreFingerprint", "StoreLocation", "StoreUpdateReport",
    "StructuredNLDoc", "SubscriptionDoc", "TagNamespace", "TakenTransition",
    "Transaction", "UndoReport", "UnresolvedModel", "UnresolvedReference",
    "ViewDoc", "WherePredicateError", "add_model", "add_model_field",
    "add_semantic_equivalence", "add_semantic_parent", "anchor_node_id",
    "anchor_status", "anchors_covering", "anchors_resolve", "apply_batch",
    "apply_effects", "as_node_id", "bare", "build_document_segments", "build_store",
    "catalog_store", "check_doc_anchors", "check_edges", "check_store",
    "compose_document", "create_annotation", "create_document", "create_model", "deep_delete",
    "deep_get", "deep_set", "delete_document", "describe_field",
    "describe_model", "describe_model_fields", "doc_exists", "doc_node_id",
    "doc_status", "doc_version", "document_ast", "document_contract_hash",
    "edge_node", "edge_nodes_of_type", "edges_blocked", "edges_from",
    "edges_holding", "edges_to", "edit_model_metadata", "edit_model_template",
    "ensure_list", "evaluate_projection_view", "events", "export_static_site",
    "extract_document_payload", "extract_payload", "extract_template_payload", "field_id", "field_node_id",
    "file_node_id", "forward_to_resident", "frontmatter_mapping", "graph_export_rdf", "graph_sparql", "graph_snapshot_networkx",
    "get_store_context", "has_rules", "index_generation", "indexed_entries",
    "indexed_model_bases", "indexed_payload", "indexed_payloads",
    "inherit_model", "init_relations", "init_store", "install_merge_driver",
    "install_package", "is_model_registered", "kind", "leaf_paths",
    "link_store", "list_annotations", "list_projection_views", "list_views", "load_derived", "load_edge_index",
    "load_registered_model", "load_runtime_documents", "locate_model_source",
    "mark_document_stale", "model_contract_changed", "model_node_id",
    "model_semantic_tags", "models_catalog", "move_path", "open_store",
    "parse_anchor_ref", "parse_code_ref", "parse_data_value", "payload_tags",
    "plan_batch", "promote_model_draft", "read_store", "rebuild_edges",
    "recent_writes", "record_anchor_from_selection", "registered_model",
    "registered_models", "reindex_model", "relation_type_node_id",
    "remove_model", "remove_model_field", "remove_semantic_parent",
    "render_document_markdown", "render_model_module", "render_model_template",
    "render_model_with_roundtrip", "render_payload", "replace_text",
    "require_store_hash", "resolve_documents", "resolve_model_ref",
    "resolve_selection", "resolve_view", "rewrite_references", "rules_check",
    "rules_explain", "runtime_document", "save_document_payload",
    "save_derived", "save_graph_snapshot", "save_projection_view", "scaffold_store", "search",
    "section_node_id", "select_documents", "semantic_tag", "serialize_document",
    "serialize_edge_node_records", "serialize_edge_records", "stale_checked_once",
    "state_history_check", "store_changes", "store_exists", "store_fingerprint",
    "store_links", "store_project_root", "strip_frontmatter", "sync_notation",
    "sync_palette", "tag_check", "tag_folder", "tag_namespaces", "tag_node_id",
    "tag_reach", "tag_tree", "take_transition", "template_anchors",
    "track_document_file", "tracked_documents", "transaction",
    "transition_findings", "undo_batches", "unlink_store", "unprepare_store",
    "unresolved_references", "update_store_indexes", "validate_document", "validate_model_draft",
    "MovePathReport", "federated_stores", "project_graph", "prune_missing_includes", "referrers", "refuse_unknown_family", "resolve_indexed_document", "run_view", "split_markdown_nodes", "untrack_document", "where_matches",
    "code_facts", "undeclared_frontmatter_keys", "find_structural_noise", "document_edges", "MissingProjectTarget", "is_record_text", "memoized_project_graph", "GraphSnapshot", "snapshot_load", "linked_rules", "rule_graph", "resolve_subject", "payload_findings", "declared_files", "indexed_documents",
    "DocumentNode", "FileNode", "ProjectGraphExtraction",
    "forget_process_caches",
    "Edge", "KnowledgeNode", "RelationFilter", "StructuredQuery", "SystemIdentity", "execute_query", "query_snapshot", "snapshot_save",
    "ViewError", "sync_spec", "extract_sections", "resolve_runtime_doc", "record_anchor", "write_anchor", "lint_plugin_interface",
    "ActivityDiagram", "AnyDiagram", "BaseDiagram", "ClassDiagram", "ComponentDiagram", "DeploymentDiagram", "DiagramStoreEnvelope", "EnforcementArtifact", "EnforcementFact", "MatrixDiagram", "ReflectionDiagram", "SequenceDiagram", "StateDiagram", "DiagramType", "AmbiguousPathError", "InvalidColorError", "NotationError", "UnknownIconError", "UnknownKindError", "UnknownNotationError", "UnknownReferenceError", "UnknownShapeError", "NotationValidationError", "NotationSpec", "PaletteSpec", "GraphFilter", "SpecHeader", "SpecSync", "NOTATION_SHAPES", "NOTATION_MODEL_REFS", "NOTATIONS_DIR", "PALETTES_DIR", "RELATION_TYPES_DIR", "check_palette", "wcag_contrast", "load_notation", "load_palette", "notation_palette", "resolve_color", "resolve_style", "catalog_entries", "component_spec_from_graph", "load_spec", "validate_spec", "projection_node_id", "sync_catalog", "notation_payload", "palette_payload", "relation_type_payload", "glyph_payload", "link_payload", "resolve_catalog_path", "find_spec_store", "discover_packages", "normalize_plugin", "graph_path", "check_anchors",
    "code_runtime_available",
    "load_store_declaration", "save_store_declaration",
    "Address", "AddressError", "AddressNotFound", "format_address", "normalize_address", "parse_address", "resolve_address",
    "retire_document", "RetireReport",
    "hooks_due",
    "CanonicalEndsReport", "EndChange", "canonicalize_relation_ends",
})

# Importados en la base y usables como `sldb.api.<nombre>` aunque fuera de `__all__`.
EXPECTED_EXTRA_PUBLIC = frozenset({
    "build_document_ir_json", "serialize_edge_node_record", "serialize_edge_record",
})


def test_api_all_is_the_base_set():
    assert len(api.__all__) == len(set(api.__all__))
    assert frozenset(api.__all__) == EXPECTED_ALL


def test_root_names_are_the_owner_module_objects():
    from sldb.anchors.code.code_facts import code_facts
    from sldb.edges.document_edges import document_edges
    from sldb.edges.graph.snapshot import snapshot_load
    from sldb.edges.graph.sparql import graph_export_rdf, graph_sparql
    from sldb.edges.project_graph.frontmatter_mapping import is_record_text
    from sldb.edges.project_graph.missing_project_target import MissingProjectTarget
    from sldb.edges.project_graph.document_node import DocumentNode
    from sldb.edges.project_graph.file_node import FileNode
    from sldb.edges.project_graph.project_graph_extraction import ProjectGraphExtraction
    from sldb.edges.project_graph.project_graph_memo import memoized_project_graph
    from sldb.store.graph.graph_io import graph_snapshot_networkx
    from sldb.store.graph.snapshot import GraphSnapshot
    from sldb.stores.declared_files import declared_files
    from sldb.stores.derived_payload import load_derived, save_derived
    from sldb.stores.documents.frontmatter_keys import undeclared_frontmatter_keys
    from sldb.stores.documents.structural_noise import find_structural_noise
    from sldb.stores.indexed_documents import indexed_documents
    from sldb.stores.rules.linked_rules import linked_rules
    from sldb.stores.rules.rule_graph import rule_graph
    from sldb.stores.rules.rule_subjects import resolve_subject
    from sldb.core.exceptions import SLDBDocumentTargetError
    from sldb.ports.process_caches import forget_process_caches
    from sldb.stores.rules.rules_on_transition import payload_findings

    owners = {"graph_export_rdf": graph_export_rdf, "graph_sparql": graph_sparql, "code_facts": code_facts, "undeclared_frontmatter_keys": undeclared_frontmatter_keys, "find_structural_noise": find_structural_noise, "document_edges": document_edges, "MissingProjectTarget": MissingProjectTarget, "is_record_text": is_record_text, "memoized_project_graph": memoized_project_graph, "GraphSnapshot": GraphSnapshot, "snapshot_load": snapshot_load, "linked_rules": linked_rules, "rule_graph": rule_graph, "resolve_subject": resolve_subject, "payload_findings": payload_findings, "declared_files": declared_files, "indexed_documents": indexed_documents, "DocumentNode": DocumentNode, "FileNode": FileNode, "ProjectGraphExtraction": ProjectGraphExtraction, "forget_process_caches": forget_process_caches, "SLDBDocumentTargetError": SLDBDocumentTargetError, "load_derived": load_derived, "save_derived": save_derived, "graph_snapshot_networkx": graph_snapshot_networkx}
    for name, owner in owners.items():
        assert name in api.__all__, name
        assert getattr(api, name) is owner, name


def test_api_public_names_are_the_base_set():
    public = {name for name in dir(api) if not name.startswith("_")}
    assert EXPECTED_ALL | EXPECTED_EXTRA_PUBLIC <= public
    for name in EXPECTED_ALL | EXPECTED_EXTRA_PUBLIC:
        assert hasattr(api, name), name
