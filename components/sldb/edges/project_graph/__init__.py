"""The declared-edge graph of a project, read from its sldb store and its files.

A project (a desk, a repository) configures where its documents live, which files are nodes
and which fields and sections declare references (`ProjectGraphConfig`); `ProjectGraph`
reads the nodes once, the store's cached edge index for tracked documents, and the text of
only the documents a reader asks about. `project_graph(store)` is the graph of the project
whose `store.yaml` declares the configuration under `project_graph`, kept per process."""

from importlib import import_module

# Reexportes perezosos (PEP 562): importar un submodulo de este paquete no arrastra
# los demas, asi un proceso que entra por un brick no cierra ciclos sobre modulos a
# medio inicializar (la fachada sldb.api si los carga, en su orden).

_EXPORTS = {
    "DeclaredFileTargets": ("sldb.edges.project_graph.declared_file_targets", "DeclaredFileTargets"), 
    "DocumentNode": ("sldb.edges.project_graph.document_node", "DocumentNode"), 
    "extract_document_nodes": ("sldb.edges.project_graph.document_nodes", "extract_document_nodes"), 
    "DocumentSurface": ("sldb.edges.project_graph.document_surface", "DocumentSurface"), 
    "FileExclusions": ("sldb.edges.project_graph.file_exclusions", "FileExclusions"), 
    "FileNode": ("sldb.edges.project_graph.file_node", "FileNode"), 
    "extract_file_nodes": ("sldb.edges.project_graph.file_nodes", "extract_file_nodes"), 
    "FileRule": ("sldb.edges.project_graph.file_rule", "FileRule"), 
    "LineMentions": ("sldb.edges.project_graph.line_mentions", "LineMentions"), 
    "MentionPattern": ("sldb.edges.project_graph.mention_pattern", "MentionPattern"), 
    "MissingProjectTarget": ("sldb.edges.project_graph.missing_project_target", "MissingProjectTarget"), 
    "MissingTargetKind": ("sldb.edges.project_graph.missing_target_kind", "MissingTargetKind"), 
    "NodeProvenance": ("sldb.edges.project_graph.node_provenance", "NodeProvenance"), 
    "ProjectEdge": ("sldb.edges.project_graph.project_edge", "ProjectEdge"), 
    "ProjectGraph": ("sldb.edges.project_graph.project_graph", "ProjectGraph"), 
    "ProjectGraphConfig": ("sldb.edges.project_graph.project_graph_config", "ProjectGraphConfig"), 
    "ProjectGraphExtraction": ("sldb.edges.project_graph.project_graph_extraction", "ProjectGraphExtraction"), 
    "ReferenceField": ("sldb.edges.project_graph.reference_field", "ReferenceField"), 
    "SectionMentions": ("sldb.edges.project_graph.section_mentions", "SectionMentions"), 
    "project_graph": ("sldb.edges.project_graph.store_project_graph", "project_graph"), 
}
__all__ = ['DeclaredFileTargets', 'DocumentNode', 'DocumentSurface', 'FileExclusions', 'FileNode', 'FileRule', 'LineMentions', 'MentionPattern', 'MissingProjectTarget', 'MissingTargetKind', 'NodeProvenance', 'ProjectEdge', 'ProjectGraph', 'ProjectGraphConfig', 'ProjectGraphExtraction', 'ReferenceField', 'SectionMentions', 'extract_document_nodes', 'extract_file_nodes', 'project_graph']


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
