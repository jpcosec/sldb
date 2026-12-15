"""Document operations: track, untrack, save payloads and navigate payload paths."""

from importlib import import_module

# Reexportes perezosos (PEP 562): importar un submodulo de este paquete no arrastra
# los demas, asi un proceso que entra por un brick no cierra ciclos sobre modulos a
# medio inicializar (la fachada sldb.api si los carga, en su orden).

_EXPORTS = {
    "document_ast": ("sldb.documents.document_ast", "document_ast"), 
    "build_document_ir_json": ("sldb.documents.document_ir_serialization", "build_document_ir_json"), 
    "runtime_document": ("sldb.documents.document_payload", "runtime_document"), 
    "leaf_paths": ("sldb.documents.leaf_paths", "leaf_paths"), 
    "extract_document_payload": ("sldb.documents.document_render", "extract_document_payload"), 
    "render_document_markdown": ("sldb.documents.document_render", "render_document_markdown"), 
    "render_model_template": ("sldb.documents.document_render", "render_model_template"), 
    "render_model_with_roundtrip": ("sldb.documents.document_render", "render_model_with_roundtrip"), 
}
__all__ = ['build_document_ir_json', 'document_ast', 'extract_document_payload', 'leaf_paths', 'render_document_markdown', 'render_model_template', 'render_model_with_roundtrip', 'runtime_document']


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
