"""Compile an sldb graph `(nodes, edges)` into a component spec (migrated from `spec2viz.graph_import`).

`component_spec_from_graph` filtra por tipo de nodo, modelo y relacion, traduce los ids
`sldb://...` a identificadores seguros y devuelve un dict listo para `yaml.dump` que valida
como `ComponentDiagram`. Same behaviour as in spec2viz; the options are grouped in `GraphFilter`,
`SpecHeader` and `NodeFields` (borrar-y-unificar.md, 2026-11-30).
"""

from __future__ import annotations

from sldb.views.notations.component_spec_build import _connected, _live_edges, _spec_data
from sldb.views.notations.component_spec_constants import DEFAULT_EXCLUDED_RELATIONS, DEFAULT_NODE_TYPES, GraphAttrs, GraphEdges, GraphFilter, GraphNodes, NodeFields, SpecHeader
from sldb.views.notations.component_spec_describe import _describe, _spec
from sldb.views.notations.component_spec_filters import _in_scope, _keeps
from sldb.views.notations.component_spec_ids import _normalize_type


def component_spec_from_graph(
    nodes: GraphNodes,
    edges: GraphEdges,
    graph_filter: GraphFilter = GraphFilter(),
    header: SpecHeader = SpecHeader(),
    attrs: GraphAttrs | None = None,
    fields: NodeFields = NodeFields(),
) -> dict:
    """Compila `(nodes, edges)` en un dict de spec `component` listo para serializar.

    `graph_filter` dice qué entra; `header`, el id, el título y la fuente; `attrs` es lo que la
    fuente declara por nodo (`load_node_link_graph`: label, kind y module mandan sobre lo que
    se deduce del id); `fields`, los campos del payload que nombran y agrupan un nodo. La
    relación `contains` se vuelve `contains: [...]` en el nodo origen; las demás se copian.
    """
    f, attrs = graph_filter, attrs or {}
    models, include = tuple(f.models or ()), tuple(f.relations or ())
    prefixes = tuple(p.rstrip(".") for p in (f.module_prefixes or ()) if p)
    types = tuple(_normalize_type(t) for t in (f.node_types or ())) or DEFAULT_NODE_TYPES
    exclude = DEFAULT_EXCLUDED_RELATIONS if f.exclude_relations is None else tuple(f.exclude_relations)
    kept = {nid: t for nid, t in nodes.items() if _keeps(nid, t, types, models) and _in_scope(nid, attrs, prefixes)}
    live_edges = _live_edges(edges, kept, include, exclude)
    kept = _connected(kept, live_edges) if f.drop_isolated else kept
    description = _describe(header.source, types, models, include, exclude, f.drop_isolated, prefixes)
    return _spec(header.spec_id, header.title, description, _spec_data(kept, live_edges, attrs, fields))
