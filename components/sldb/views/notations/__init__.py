"""Notations and projection views API for SLDB."""

from __future__ import annotations

from sldb.views.notations.notation_sync import (
    NotationSync,
    PaletteSync,
    SyncReport,
    sync_notation,
    sync_palette,
)
from sldb.views.notations.notation_view import (
    FRAGMENT_KINDS,
    ViewError,
    flatten,
    fragment_kind,
    fragments_of,
    link_order,
    lookup,
    matches,
    render_keyword,
    render_template,
    resolve_documents,
    resolve_view,
)
from sldb.views.notations.spec_models import load_spec, validate_spec
from sldb.views.notations.spec_sync import SpecSync, sync_spec
from sldb.views.notations.spec_catalog import catalog_entries
from sldb.views.notations.spec_catalog_check import check_catalog
from sldb.views.notations.spec_catalog_sync import sync_catalog
from sldb.views.notations.spec_edges import spec_edges
from sldb.views.notations.spec_elements import spec_elements
from sldb.views.notations.spec_notation import resolve_spec_notation
from sldb.views.notations.spec_refs import edge_name, find_store, node_ref, relation_token, spec_style_kinds, stage_id, to_slash_ref
from sldb.views.notations.spec_sync_report import format_notation_report, format_report, report_findings
from sldb.views.notations.component_spec_constants import CONTAINS_RELATION, DEFAULT_EXCLUDED_RELATIONS, DEFAULT_NODE_TYPES, GraphFilter, NodeFields, SpecHeader
from sldb.views.notations.component_spec_graph import component_spec_from_graph
from sldb.views.notations.component_spec_ids import document_ref, node_kind, sanitize_id
from sldb.views.notations.component_spec_loaders import index_graph, load_node_link, load_node_link_graph
from sldb.views.notations.component_spec_python import component_spec_from_python
from sldb.views.notations.component_spec_python_build import write_component_spec
from sldb.views.notations.projection_view import (
    evaluate_projection_view,
    list_projection_views,
    node_id,
    save_projection_view,
)
from sldb.views.notations.catalog_paths import resolve_catalog_path, split_fragment
from sldb.models.notation.diagram_specs import (
    ActivityDiagram,
    ClassDiagram,
    ComponentDiagram,
    DeploymentDiagram,
    MatrixDiagram,
    ReflectionDiagram,
    SequenceDiagram,
    StateDiagram,
)
from sldb.models.notation.diagram_specs.base.base_diagram import BaseDiagram, DiagramType
from sldb.models.notation.diagram_specs.reflection.enforcement_artifact import EnforcementArtifact
from sldb.models.notation.diagram_specs.reflection.enforcement_fact import EnforcementFact
from sldb.models.notation.diagram_specs.loader.any_diagram import AnyDiagram
from sldb.models.notation.diagram_specs.catalog.diagram_store_envelope import DiagramStoreEnvelope
from sldb.notations import AmbiguousPathError, NotationError, UnknownNotationError, UnknownReferenceError
from sldb.notations.notation_constants import SHAPES
from sldb.notations.notation_spec import NotationSpec
from sldb.notations.palette_spec import PaletteSpec
from sldb.notations.notation_files import load_notation
from sldb.notations.notation_palette import notation_palette
from sldb.notations.palette_checks import check_palette
from sldb.notations.wcag_contrast import contrast
from sldb.notations.color_resolution import resolve_color
from sldb.notations.errors.validation_error import ValidationError
from sldb.notations.errors.invalid_color_error import InvalidColorError
from sldb.notations.errors.unknown_icon_error import UnknownIconError
from sldb.notations.errors.unknown_kind_error import UnknownKindError
from sldb.notations.errors.unknown_shape_error import UnknownShapeError
from sldb.notations.palette_files import load_palette
from sldb.notations.styling import resolve_style

__all__ = [
    "SHAPES", "NotationSpec", "PaletteSpec", "load_notation", "notation_palette", "check_palette", "contrast", "resolve_color",
    "ValidationError", "InvalidColorError", "UnknownIconError", "UnknownKindError", "UnknownShapeError",
    "resolve_view",
    "resolve_documents",
    "evaluate_projection_view",
    "list_projection_views",
    "save_projection_view",
    "load_spec",
    "validate_spec",
    "SpecSync", "sync_spec", "check_catalog", "sync_catalog", "catalog_entries", "spec_elements", "spec_edges",
    "resolve_spec_notation", "format_report", "format_notation_report", "report_findings",
    "edge_name", "find_store", "node_ref", "relation_token", "spec_style_kinds", "stage_id", "to_slash_ref",
    "component_spec_from_graph",
    "GraphFilter",
    "NodeFields",
    "SpecHeader",
    "component_spec_from_python",
    "write_component_spec",
    "load_node_link",
    "load_node_link_graph",
    "index_graph",
    "node_kind",
    "document_ref",
    "sanitize_id",
    "DEFAULT_NODE_TYPES",
    "DEFAULT_EXCLUDED_RELATIONS",
    "CONTAINS_RELATION",
    "sync_notation",
    "sync_palette",
    "ViewError",
    "SyncReport",
    "PaletteSync",
    "NotationSync",
    "flatten",
    "lookup",
    "render_template",
    "render_keyword",
    "matches",
    "link_order",
    "fragments_of",
    "fragment_kind",
    "FRAGMENT_KINDS",
    "node_id",
    "ActivityDiagram",
    "AmbiguousPathError",
    "AnyDiagram",
    "BaseDiagram",
    "ClassDiagram",
    "ComponentDiagram",
    "DeploymentDiagram",
    "DiagramStoreEnvelope",
    "DiagramType",
    "EnforcementArtifact",
    "EnforcementFact",
    "MatrixDiagram",
    "NotationError",
    "ReflectionDiagram",
    "SequenceDiagram",
    "StateDiagram",
    "UnknownNotationError",
    "UnknownReferenceError",
    "load_palette",
    "resolve_catalog_path",
    "resolve_style",
    "split_fragment",
]

# `sldb.notations` es vocabulario (capa 0) y no puede importar `sldb.api`: le conectamos el parser.
from sldb.notations.where_check import connect_where_check as _connect_where_check


def _where_matches(expression, _ignored):
    # Diferido: importar la fachada aca arrastraba todos los bricks y cerraba un ciclo
    # cuando la entrada era un modulo de otro brick (p. ej. stores.corpus).
    from sldb.api.where import where_matches

    return where_matches(expression, {})


_connect_where_check(lambda expression: _where_matches(expression, {}))
