"""The graph layer as a library: query, traverse, analyse, and the portable snapshot format."""

from importlib import import_module

# Reexportes perezosos (PEP 562): importar un submodulo de este paquete no arrastra
# los demas, asi un proceso que entra por un brick no cierra ciclos sobre modulos a
# medio inicializar (la fachada sldb.api si los carga, en su orden).

_EXPORTS = {
    "graph_central": ("sldb.edges.graph.analyze", "graph_central"), 
    "graph_components": ("sldb.edges.graph.analyze", "graph_components"), 
    "graph_cycles": ("sldb.edges.graph.analyze", "graph_cycles"), 
    "graph_islands": ("sldb.edges.graph.analyze", "graph_islands"), 
    "graph_isolated": ("sldb.edges.graph.analyze", "graph_isolated"), 
    "graph_layers": ("sldb.edges.graph.analyze", "graph_layers"), 
    "graph_order": ("sldb.edges.graph.analyze", "graph_order"), 
    "graph_path": ("sldb.edges.graph.analyze", "graph_path"), 
    "graph_paths": ("sldb.edges.graph.analyze", "graph_paths"), 
    "graph_similar": ("sldb.edges.graph.analyze", "graph_similar"), 
    "execute_query": ("sldb.edges.graph.execute", "execute_query"), 
    "graph_get": ("sldb.edges.graph.execute", "graph_get"), 
    "graph_list": ("sldb.edges.graph.execute", "graph_list"), 
    "query_snapshot": ("sldb.edges.graph.execute", "query_snapshot"), 
    "collect_neighborhood": ("sldb.edges.graph.neighborhood", "collect_neighborhood"), 
    "collect_neighborhood_by_direction": ("sldb.edges.graph.neighborhood", "collect_neighborhood_by_direction"), 
    "ingest_sldb": ("sldb.edges.graph.snapshot", "ingest_sldb"), 
    "snapshot_load": ("sldb.edges.graph.snapshot", "snapshot_load"), 
    "snapshot_save": ("sldb.edges.graph.snapshot", "snapshot_save"), 
    "bare": ("sldb.edges.graph.traverse", "bare"), 
    "children": ("sldb.edges.graph.traverse", "children"), 
    "descendants": ("sldb.edges.graph.traverse", "descendants"), 
    "exists": ("sldb.edges.graph.traverse", "exists"), "kind": ("sldb.edges.graph.traverse", "kind"), 
    "neighbors_via": ("sldb.edges.graph.traverse", "neighbors_via"), 
    "parent": ("sldb.edges.graph.traverse", "parent"), "roots": ("sldb.edges.graph.traverse", "roots"), 
    "sources": ("sldb.edges.graph.traverse", "sources"), 
    "targets": ("sldb.edges.graph.traverse", "targets"), 
    "index_from_snapshot": ("sldb.store.graph.convert", "index_from_snapshot"), 
    "snapshot_from_index": ("sldb.store.graph.convert", "snapshot_from_index"), 
    "load_graph": ("sldb.store.graph.graph_io", "load_graph"), 
    "save_graph": ("sldb.store.graph.graph_io", "save_graph"), 
    "sldb_semantic_export_to_snapshot": ("sldb.store.graph.ingest_sldb", "sldb_semantic_export_to_snapshot"), 
    "FacetFilter": ("sldb.store.graph.language", "FacetFilter"), 
    "GraphScope": ("sldb.store.graph.language", "GraphScope"), 
    "RelationFilter": ("sldb.store.graph.language", "RelationFilter"), 
    "StructuredQuery": ("sldb.store.graph.language", "StructuredQuery"), 
    "Edge": ("sldb.store.graph.edge", "Edge"), 
    "SystemIdentity": ("sldb.store.graph.identity", "SystemIdentity"), 
    "KnowledgeNode": ("sldb.store.graph.node", "KnowledgeNode"), 
    "GraphNode": ("sldb.store.graph.node_view", "GraphNode"), 
    "QueryResult": ("sldb.store.graph.query_result", "QueryResult"), 
    "GraphSnapshot": ("sldb.store.graph.snapshot", "GraphSnapshot"), 
}
__all__ = ['graph_central', 'graph_components', 'graph_cycles', 'graph_islands', 'graph_isolated', 'graph_layers', 'graph_order', 'graph_path', 'graph_paths', 'graph_similar', 'execute_query', 'graph_get', 'graph_list', 'query_snapshot', 'collect_neighborhood', 'collect_neighborhood_by_direction', 'ingest_sldb', 'snapshot_load', 'snapshot_save', 'bare', 'children', 'descendants', 'exists', 'kind', 'neighbors_via', 'parent', 'roots', 'sources', 'targets', 'index_from_snapshot', 'snapshot_from_index', 'load_graph', 'save_graph', 'sldb_semantic_export_to_snapshot', 'FacetFilter', 'GraphScope', 'RelationFilter', 'StructuredQuery', 'Edge', 'SystemIdentity', 'KnowledgeNode', 'GraphNode', 'QueryResult', 'GraphSnapshot']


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
