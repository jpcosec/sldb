"""sldb's library API: the store, model and document operations the CLI performs, as functions.

Consumers (pron, deskops, graph_ui...) call these instead of instantiating `sldb.cli` command
classes with fake argparse namespaces. Each operation that names a store opens it the way a
CLI command does (`open_store`), returns a pydantic model instead of printing, and raises
`sldb.core.exceptions` errors instead of exiting. Layering: `sldb.cli` -> `sldb.api` ->
`sldb.store` / `sldb.runtime` / `sldb.core`; nothing here imports `sldb.cli`.
"""

from __future__ import annotations

from sldb.stores.hooks_due import hooks_due
from sldb.anchors.anchor_status import anchor_status
from sldb.stores.check_doc_anchors import check_doc_anchors
from sldb.store.address import Address
from sldb.store.address_error import AddressError
from sldb.store.address_format import format_address
from sldb.store.address_legacy import normalize_legacy as normalize_address
from sldb.store.address_parse import parse_address
from sldb.stores.address_not_found import AddressNotFound
from sldb.stores.address_resolve import resolve_address
from sldb.anchors.anchors_covering import anchors_covering
from sldb.anchors.resolve_pointers import anchors_resolve, payload_tags, tag_reach
from sldb.anchors.anchor_ref import parse_anchor_ref
from sldb.anchors.resolve_selection import record_anchor_from_selection, resolve_selection
from sldb.models.code_ref import parse_code_ref
from sldb.stores.documents.apply_batch import apply_batch, plan_batch
from sldb.stores.documents.batch_edges import EdgeRejection
from sldb.stores.documents.undo_batches import undo_batches
from sldb.stores.documents.nothing_to_undo import NothingToUndo
from sldb.stores.documents.undo_report import UndoReport
from sldb.stores.documents.batch_report import BatchReport
from sldb.stores.documents.create_document import create_document
from sldb.stores.documents.delete_document import delete_document
from sldb.edges.retire_document import retire_document
from sldb.edges.retire_report import RetireReport
from sldb.stores.documents.move_path import move_path
from sldb.stores.documents.move_path_report import MovePathReport
from sldb.stores.documents.transaction import RollbackError, Transaction, transaction
from sldb.stores.documents import document_ast, build_document_ir_json, leaf_paths, runtime_document, extract_document_payload, render_document_markdown, render_model_template, render_model_with_roundtrip
from sldb.stores.documents.runtime_documents import InvalidDocument, RuntimeDocuments, UnresolvedModel, load_runtime_documents
from sldb.stores.documents.select_documents import select_documents
from sldb.stores.documents.selector import Selector
from sldb.stores.documents.document_reference import DocumentReference
from sldb.stores.documents.document_serialization import serialize_document
from sldb.stores.documents.extract_payload import extract_payload
from sldb.stores.documents.extract_template_payload import extract_template_payload
from sldb.stores.documents.validate_document import validate_document
from sldb.stores.documents.payload_path_reading import deep_get, ensure_list
from sldb.stores.documents.payload_path_writing import deep_delete, deep_set
from sldb.stores.documents.payload_save import save_document_payload
from sldb.stores.documents.replace_text import replace_text
from sldb.stores.documents.track_document_file import track_document_file
from sldb.stores.documents.untrack_document import untrack_document
from sldb.edges.check_edges import check_edges
from sldb.edges.edge_check_report import EdgeCheckReport
from sldb.stores.edge_reading import edge_node, edge_nodes_of_type, edges_from, edges_to, load_edge_index
from sldb.edges.apply_effects import apply_effects
from sldb.edges.take_transition import TakenTransition, take_transition
from sldb.edges.state_history_check import state_history_check
from sldb.edges.edges_blocked import edges_blocked
from sldb.edges.edges_holding import edges_holding
from sldb.edges.project_graph import ProjectGraph, ProjectGraphConfig, project_graph
from sldb.edges.referrer import Referrer
from sldb.edges.referrers import referrers
from sldb.edges.annotations import create_annotation, list_annotations
from sldb.edges.rewrite_references import rewrite_references
from sldb.edges.canonical_end_change import EndChange
from sldb.edges.canonical_ends_report import CanonicalEndsReport
from sldb.edges.canonical_ends import canonicalize_relation_ends
from sldb.edges.rewrite_report import RewriteReport
from sldb.stores.schema.model_registry.remove_model import remove_model
from sldb.stores.schema.model_registry.inherit_model import inherit_model
from sldb.models.structured_doc import StructuredNLDoc
from sldb.models.notation_models import (
    GlyphDoc,
    LinkDoc,
    NotationDoc,
    PaletteDoc,
    SpecDoc,
    SpecNodeDoc,
    ViewDoc,
)
from sldb.views.notations import (
    evaluate_projection_view,
    list_projection_views,
    resolve_documents,
    resolve_view,
    save_projection_view,
    sync_notation,
    sync_palette,
)
from sldb.views import export_static_site, list_views, run_view
from sldb.views.static_site_page import StaticSitePage
from sldb.views.static_site_report import StaticSiteReport
from sldb.edges.unresolved_references import unresolved_references
from sldb.store.edge_index.unresolved_reference import UnresolvedReference
from sldb.edges.edge_serialization import serialize_edge_node_record, serialize_edge_node_records, serialize_edge_record, serialize_edge_records
from sldb.stores.init_relations import init_relations
from sldb.stores.rebuild_edges import mark_document_stale, rebuild_edges
from sldb.stores.relations_init_report import RelationsInitReport
from sldb.stores.schema.model_drafts.draft_document_check import DraftDocumentCheck
from sldb.stores.schema.model_drafts.draft_validation import promote_model_draft, validate_model_draft
from sldb.stores.schema.model_drafts.draft_validation_report import DraftValidationReport
from sldb.stores.schema.model_drafts.field_drafts import add_model_field, remove_model_field
from sldb.stores.schema.model_drafts.model_draft import ModelDraft
from sldb.stores.schema.model_drafts.model_source import ModelSource
from sldb.stores.schema.model_drafts.source_location import locate_model_source
from sldb.stores.schema.model_drafts.template_drafts import edit_model_template
from sldb.stores.schema.model_registry.template_anchors import template_anchors
from sldb.stores.schema.model_drafts.metadata_drafts import edit_model_metadata
from sldb.stores.schema.model_create.create_model import create_model
from sldb.stores.schema.model_create.field_decl import FieldDecl
from sldb.stores.schema.model_create.model_generation import render_model_module
from sldb.stores.schema.model_registry.models_catalog import models_catalog
from sldb.stores.schema.model_registry.load_registered_model import registered_model
from sldb.stores.store_context import get_store_context
from sldb.stores.documents.data_values import parse_data_value
from sldb.stores.schema.model_create.model_declaration import ModelDeclaration
from sldb.stores.schema.model_create.model_check import ModelCheck
from sldb.stores.schema.model_registry.add_model import add_model
from sldb.api.search import search
from sldb.stores.tags.semantic import add_semantic_equivalence, add_semantic_parent, remove_semantic_parent, semantic_tag
from sldb.stores.tags import tag_check, tag_folder, tag_namespaces, tag_tree
from sldb.stores.rules import refuse_unknown_family, rules_check, rules_explain, transition_findings
from sldb.stores.where_matches import where_matches
from sldb.core.exceptions import AmbiguousSelectionError, ConflictError, SLDBDocumentTargetError, SLDBError, SLDBModelError, SLDBRuleViolationError, SLDBStoreError, SLDBStoreNotFoundError, SLDBStoreNotPreparedError, SLDBValidationError, WherePredicateError
from sldb.models.relation_doc import RelationDoc
from sldb.models.relation_type_doc import RelationTypeDoc
from sldb.stores.documents.render_payload import render_payload
from sldb.stores.documents.split_markdown_nodes import split_markdown_nodes
from sldb.stores.documents.document_contract_hash import document_contract_hash
from sldb.stores.documents.compose_document import compose_document
from sldb.stores.schema.model_registry.model_semantic_tags import model_semantic_tags
from sldb.stores.schema.model_registry.model_contract_changed import model_contract_changed
from sldb.stores.store_project_root import store_project_root
from sldb.stores.index_generation import index_generation
from sldb.stores.derived_payload import load_derived, save_derived
from sldb.stores.forward_to_resident import forward_to_resident
from sldb.edges.graph.save_graph_snapshot import save_graph_snapshot
from sldb.store.graph.graph_io import graph_snapshot_networkx
from sldb.stores.documents.document_serialization import doc_version
from sldb.stores.schema.model_registry.describe_model import describe_model
from sldb.stores.schema.model_registry.load_registered_model import load_registered_model
from sldb.stores.schema.model_registry.model_description import ModelDescription
from sldb.stores.schema.model_registry.model_document_summary import ModelDocumentSummary
from sldb.stores.schema.model_registry.model_field_summary import ModelFieldSummary
from sldb.stores.schema.model_registry.model_reference import resolve_model_ref
from sldb.stores.schema.model_registry.model_registration import ModelRegistration
from sldb.stores.schema.model_registry.registered_model import RegisteredModel
from sldb.stores.schema.model_registry.reindex_model import reindex_model
from sldb.stores.schema.describe_field import describe_field, describe_model_fields
from sldb.models.field_schema.description import FieldDescription
from sldb.anchors.segments import CompositionPiece, CompositionSpec, DocumentSegments, FieldSegment, LiteralSegment, Segment, SourceRef, build_document_segments
from sldb.stores.doc_ref_status import DocRefStatus
from sldb.stores.doc_status import doc_exists, doc_status
from sldb.stores.tracked_documents import tracked_documents
from sldb.stores.ambiguous_document import AmbiguousDocument
from sldb.api.install_package import install_package
from sldb.stores.packages.package_declaration import PackageDeclaration
from sldb.stores.packages.package_model import PackageModel
from sldb.stores.packages.package_install_report import PackageInstallReport
from sldb.stores.build_store import build_store
from sldb.stores.prune_missing_includes import prune_missing_includes
from sldb.stores.scaffold_report import ScaffoldReport
from sldb.stores.scaffold_store import scaffold_store
from sldb.stores.seed import Seed
from sldb.stores.store_declaration import StoreDeclaration
from sldb.stores.tag_namespace import TagNamespace
from sldb.stores.indexed_documents import indexed_documents, indexed_entries, indexed_payload
from sldb.stores.resolve_indexed_document import indexed_model_bases, indexed_payloads, resolve_indexed_document
from sldb.stores.init_store import init_store
from sldb.stores.link_store import link_store
from sldb.stores.unlink_store import unlink_store
from sldb.stores.schema.model_registry.registration_query import is_model_registered, registered_models
from sldb.stores.linked_store import LinkedStore
from sldb.stores.open_store import open_store
from sldb.stores import stale_refresh as _stale_refresh  # noqa: F401  registers the index build and the stale sweep on open_store
from sldb.stores.stale_refresh import stale_checked_once
from sldb.stores.read_store import read_store, store_exists, unprepare_store
from sldb.stores.store_check import check_store
from sldb.stores.store_changes import store_changes
from sldb.stores.events import events
from sldb.models.subscription_doc import SubscriptionDoc
from sldb.stores.recent_writes import recent_writes
from sldb.stores.store_fingerprint import require_store_hash, store_fingerprint
from sldb.stores.store_links import store_links
from sldb.store.catalog import catalog_store
from sldb.edges.project_graph.frontmatter_mapping import frontmatter_mapping, is_record_text
from sldb.links.sections import strip_frontmatter
from sldb.stores.store_location import StoreLocation
from sldb.stores.apply_declaration import DeclaredStore
from sldb.stores.merge_driver_install import install_merge_driver
from sldb.stores.rules.rules_on_transition import has_rules, payload_findings
from sldb.store.edge_index.federation import federated_stores
from sldb.stores.store_update_report import StoreUpdateReport
from sldb.stores.update_store_indexes import update_store_indexes
from sldb.store.edge_index.edge_index import EdgeIndex
from sldb.store.edge_index.edge_rebuild_report import EdgeRebuildReport
from sldb.store.edge_index.node_ids import anchor_node_id, as_node_id, bare, doc_node_id, field_node_id, file_node_id, kind, model_node_id, relation_type_node_id, section_node_id, tag_node_id
from sldb.store.models.edge_node_record import EdgeNodeRecord
from sldb.store.models.edge_record import EdgeRecord
from sldb.store.models.document_hashes import DocumentHashes
from sldb.store.models.store_fingerprint import StoreFingerprint
from sldb.stores.corpus import (
    Corpus,
    CorpusEntry,
    FieldEntry,
    FieldHit,
    FieldProjection,
    Hit,
    IndexProjection,
    field_id,
)
from sldb.anchors.code.code_facts import code_facts
from sldb.ports.process_caches import forget_process_caches
from sldb.edges.document_edges import document_edges
from sldb.edges.graph.snapshot import snapshot_load
from sldb.edges.graph.sparql import graph_export_rdf, graph_sparql
from sldb.edges.project_graph.missing_project_target import MissingProjectTarget
from sldb.edges.project_graph.document_node import DocumentNode
from sldb.edges.project_graph.file_node import FileNode
from sldb.edges.project_graph.project_graph_extraction import ProjectGraphExtraction
from sldb.edges.project_graph.project_graph_memo import memoized_project_graph
from sldb.store.graph.snapshot import GraphSnapshot
from sldb.stores.declared_files import declared_files
from sldb.stores.documents.frontmatter_keys import undeclared_frontmatter_keys
from sldb.stores.documents.structural_noise import find_structural_noise
from sldb.stores.rules.linked_rules import linked_rules
from sldb.stores.rules.rule_graph import rule_graph
from sldb.stores.rules.rule_subjects import resolve_subject

from sldb.store.graph.edge import Edge
from sldb.store.graph.node import KnowledgeNode
from sldb.store.graph.language.relation_filter import RelationFilter
from sldb.store.graph.language.structured_query import StructuredQuery
from sldb.store.graph.identity import SystemIdentity
from sldb.edges.graph.execute import execute_query, query_snapshot
from sldb.edges.graph.snapshot import snapshot_save
from sldb.views.notations.view_error import ViewError
from sldb.views.notations.spec_sync import sync_spec
from sldb.stores.documents.records.extract import extract_sections
from sldb.stores.documents.records.resolve import resolve_runtime_doc
from sldb.anchors.record_anchor import record_anchor
from sldb.anchors.anchor_docs import write_anchor

from sldb.models.notation.diagram_specs.activity.activity_diagram import ActivityDiagram
from sldb.models.notation.diagram_specs.loader.any_diagram import AnyDiagram
from sldb.models.notation.diagram_specs.base.base_diagram import BaseDiagram
from sldb.models.notation.diagram_specs.class_diagram.class_diagram import ClassDiagram
from sldb.models.notation.diagram_specs.component.component_diagram import ComponentDiagram
from sldb.models.notation.diagram_specs.deployment.deployment_diagram import DeploymentDiagram
from sldb.models.notation.diagram_specs.catalog.diagram_store_envelope import DiagramStoreEnvelope
from sldb.models.notation.diagram_specs.reflection.enforcement_artifact import EnforcementArtifact
from sldb.models.notation.diagram_specs.reflection.enforcement_fact import EnforcementFact
from sldb.models.notation.diagram_specs.matrix.matrix_diagram import MatrixDiagram
from sldb.models.notation.diagram_specs.reflection.reflection_diagram import ReflectionDiagram
from sldb.models.notation.diagram_specs.sequence.sequence_diagram import SequenceDiagram
from sldb.models.notation.diagram_specs.state.state_diagram import StateDiagram
from sldb.notations.diagram_type import DiagramType
from sldb.notations.errors.ambiguous_path_error import AmbiguousPathError
from sldb.notations.errors.invalid_color_error import InvalidColorError
from sldb.notations.errors.notation_error import NotationError
from sldb.notations.errors.unknown_icon_error import UnknownIconError
from sldb.notations.errors.unknown_kind_error import UnknownKindError
from sldb.notations.errors.unknown_notation_error import UnknownNotationError
from sldb.notations.errors.unknown_reference_error import UnknownReferenceError
from sldb.notations.errors.unknown_shape_error import UnknownShapeError
from sldb.notations.errors.validation_error import ValidationError as NotationValidationError
from sldb.notations.notation_constants import SHAPES as NOTATION_SHAPES
from sldb.notations.notation_spec import NotationSpec
from sldb.notations.palette_spec import PaletteSpec
from sldb.notations.palette_checks import check_palette
from sldb.notations.wcag_contrast import contrast as wcag_contrast
from sldb.notations.notation_files import load_notation
from sldb.notations.palette_files import load_palette
from sldb.notations.notation_palette import notation_palette
from sldb.notations.color_resolution import resolve_color
from sldb.notations.styling import resolve_style
from sldb.views.notations.graph_filter import GraphFilter
from sldb.views.notations.spec_header import SpecHeader
from sldb.views.notations.spec_sync import SpecSync
from sldb.views.notations.spec_catalog import catalog_entries
from sldb.views.notations.component_spec_graph import component_spec_from_graph
from sldb.views.notations.spec_models import load_spec, validate_spec
from sldb.views.notations.projection_constants import node_id as projection_node_id
from sldb.views.notations.spec_catalog_sync import sync_catalog
from sldb.views.notations.notation_payloads import notation_payload, palette_payload, relation_type_payload
from sldb.views.notations.glyph_payload import glyph_payload
from sldb.views.notations.link_payload import link_payload
from sldb.views.notations.catalog_paths import resolve_catalog_path
from sldb.views.notations.sync_constants import MODEL_REFS as NOTATION_MODEL_REFS
from sldb.views.notations.sync_constants import NOTATIONS_DIR, PALETTES_DIR, RELATION_TYPES_DIR
from sldb.stores.spec_refs import find_store as find_spec_store
from sldb.stores.packages.discovery import discover_packages, normalize_plugin
from sldb.stores.packages.plugin_interface_lint import lint_plugin_interface
from sldb.edges.graph.analyze import graph_path
from sldb.anchors.check_anchors import check_anchors

from sldb.code.runtime import available as code_runtime_available
from sldb.stores.store_declaration import load_declaration as load_store_declaration
from sldb.stores.store_declaration import save_declaration as save_store_declaration

__all__ = [
    "Address", "AddressError", "AddressNotFound", "format_address", "normalize_address", "parse_address", "resolve_address",
    "Corpus", "CorpusEntry", "FieldEntry", "FieldHit", "FieldProjection",
    "Hit", "IndexProjection", "field_id", "CompositionPiece", "CompositionSpec", "DocumentSegments", "FieldSegment",
    "LiteralSegment", "Segment", "SourceRef", "build_document_segments",
    "DocumentHashes", "DocumentReference", "DraftDocumentCheck", "DraftValidationReport",
    "EdgeCheckReport", "EdgeIndex", "EdgeNodeRecord", "EdgeRebuildReport",
    "EdgeRecord", "FieldDecl", "FieldDescription", "LinkedStore", "ModelCheck", "ModelDeclaration", "ModelDescription",
    "ModelDocumentSummary", "ModelDraft", "ModelFieldSummary", "ModelRegistration",
    "ModelSource", "RegisteredModel", "RelationsInitReport", "StoreFingerprint",
    "StoreLocation", "DeclaredStore", "has_rules", "install_merge_driver", "federated_stores", "StoreUpdateReport", "add_model", "add_model_field",
    "create_model", "render_model_module", "get_store_context", "models_catalog", "parse_data_value", "registered_model", "anchor_node_id", "as_node_id", "bare", "anchors_covering", "anchor_status", "anchors_resolve", "check_doc_anchors", "check_edges", "check_store", "parse_anchor_ref", "parse_code_ref", "payload_tags", "record_anchor_from_selection", "resolve_selection", "tag_reach",
    "store_fingerprint", "require_store_hash", "recent_writes", "events", "SubscriptionDoc", "create_document", "deep_delete", "deep_get", "deep_set",
    "delete_document", "retire_document", "RetireReport", "hooks_due", "describe_field", "describe_model", "describe_model_fields",
    "doc_node_id", "document_ast", "edge_node", "edge_nodes_of_type", "edges_from", "store_changes",
    "edges_to", "edit_model_metadata", "edit_model_template", "template_anchors", "ensure_list", "extract_document_payload",
    "field_node_id", "file_node_id", "init_relations", "init_store", "kind", "link_store", "unlink_store",
    "load_edge_index", "leaf_paths", "load_runtime_documents", "RuntimeDocuments", "InvalidDocument", "UnresolvedModel",
    "load_registered_model", "locate_model_source", "mark_document_stale", "model_node_id", "open_store", "read_store", "stale_checked_once", "store_exists", "unprepare_store", "extract_payload", "extract_template_payload", "validate_document",
    "promote_model_draft", "rebuild_edges", "reindex_model", "relation_type_node_id",
    "remove_model_field", "render_document_markdown", "render_model_template", "render_model_with_roundtrip", "render_payload", "split_markdown_nodes", "document_contract_hash", "compose_document", "model_semantic_tags", "model_contract_changed", "store_project_root", "index_generation", "load_derived", "save_derived", "forward_to_resident", "save_graph_snapshot", "graph_snapshot_networkx", "SLDBError", "SLDBDocumentTargetError", "SLDBModelError", "SLDBRuleViolationError", "RelationTypeDoc",
    "resolve_model_ref", "runtime_document", "save_document_payload", "search",
    "section_node_id", "serialize_document", "serialize_edge_node_records",
    "serialize_edge_records", "tag_node_id", "track_document_file", "untrack_document",
    "update_store_indexes", "validate_model_draft", "AmbiguousSelectionError", "Selector", "select_documents",
    "DocRefStatus", "doc_exists", "doc_status", "tracked_documents", "AmbiguousDocument", "indexed_entries", "indexed_model_bases", "indexed_payload", "indexed_payloads", "resolve_indexed_document", "store_links", "catalog_store", "frontmatter_mapping", "strip_frontmatter",
    "WherePredicateError", "apply_effects", "take_transition", "TakenTransition", "state_history_check", "edges_blocked", "edges_holding", "refuse_unknown_family", "rules_check", "rules_explain", "transition_findings", "remove_model", "where_matches", "inherit_model", "is_model_registered", "registered_models",
    "StructuredNLDoc", "UnresolvedReference", "unresolved_references",
    "BatchReport", "ConflictError", "EdgeRejection", "SLDBStoreError", "SLDBStoreNotFoundError", "SLDBStoreNotPreparedError", "SLDBValidationError", "RelationDoc", "doc_version", "RollbackError", "Transaction", "apply_batch", "plan_batch", "NothingToUndo", "UndoReport", "undo_batches", "move_path", "MovePathReport", "transaction",
    "ScaffoldReport", "Seed", "StoreDeclaration", "build_store", "scaffold_store", "prune_missing_includes",
    "install_package", "PackageDeclaration", "PackageModel", "PackageInstallReport",
    "ProjectGraph", "ProjectGraphConfig", "project_graph",
    "Referrer", "create_annotation", "list_annotations", "RewriteReport", "referrers", "rewrite_references", "CanonicalEndsReport", "EndChange", "canonicalize_relation_ends",
    "GlyphDoc", "LinkDoc", "NotationDoc", "PaletteDoc", "SpecDoc", "SpecNodeDoc", "ViewDoc",
    "resolve_view", "resolve_documents", "evaluate_projection_view", "list_projection_views", "save_projection_view", "sync_notation", "sync_palette",
    "list_views", "run_view", "export_static_site", "StaticSitePage", "StaticSiteReport",
    "TagNamespace", "add_semantic_equivalence", "add_semantic_parent", "remove_semantic_parent", "semantic_tag",
    "replace_text", "tag_check", "tag_folder", "tag_namespaces", "tag_tree",
    "code_facts", "undeclared_frontmatter_keys", "find_structural_noise", "document_edges", "MissingProjectTarget", "is_record_text", "memoized_project_graph", "GraphSnapshot", "snapshot_load", "graph_export_rdf", "graph_sparql", "linked_rules", "rule_graph", "resolve_subject", "payload_findings", "declared_files", "indexed_documents",
    "DocumentNode", "FileNode", "ProjectGraphExtraction",
    "Edge", "KnowledgeNode", "RelationFilter", "StructuredQuery", "SystemIdentity", "execute_query", "query_snapshot", "snapshot_save",
    "ViewError", "sync_spec", "extract_sections", "resolve_runtime_doc", "record_anchor", "write_anchor",
    "ActivityDiagram", "AnyDiagram", "BaseDiagram", "ClassDiagram", "ComponentDiagram", "DeploymentDiagram", "DiagramStoreEnvelope", "EnforcementArtifact", "EnforcementFact", "MatrixDiagram", "ReflectionDiagram", "SequenceDiagram", "StateDiagram", "DiagramType", "AmbiguousPathError", "InvalidColorError", "NotationError", "UnknownIconError", "UnknownKindError", "UnknownNotationError", "UnknownReferenceError", "UnknownShapeError", "NotationValidationError", "NotationSpec", "PaletteSpec", "GraphFilter", "SpecHeader", "SpecSync", "NOTATION_SHAPES", "NOTATION_MODEL_REFS", "NOTATIONS_DIR", "PALETTES_DIR", "RELATION_TYPES_DIR", "check_palette", "wcag_contrast", "load_notation", "load_palette", "notation_palette", "resolve_color", "resolve_style", "catalog_entries", "component_spec_from_graph", "load_spec", "validate_spec", "projection_node_id", "sync_catalog", "notation_payload", "palette_payload", "relation_type_payload", "glyph_payload", "link_payload", "resolve_catalog_path", "find_spec_store", "discover_packages", "normalize_plugin", "graph_path", "check_anchors",
    "code_runtime_available", "load_store_declaration", "save_store_declaration",
    "forget_process_caches", "lint_plugin_interface",
    ]
