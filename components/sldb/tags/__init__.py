"""Tag namespaces as the store declares them (GD27, docs/architecture/tags.md): the tree of a
namespace, where a tag places a document, and the checks of every namespace."""

from importlib import import_module

# Reexportes perezosos (PEP 562): importar un submodulo de este paquete no arrastra
# los demas, asi un proceso que entra por un brick no cierra ciclos sobre modulos a
# medio inicializar (la fachada sldb.api si los carga, en su orden).

_EXPORTS = {
    "tag_check": ("sldb.tags.tag_check", "tag_check"), 
    "tag_namespaces": ("sldb.tags.tag_check", "tag_namespaces"), 
    "tag_evaluations": ("sldb.tags.tag_evaluation", "tag_evaluations"), 
    "tag_report": ("sldb.tags.tag_evaluation", "tag_report"), 
    "tag_folder": ("sldb.tags.tag_folder", "tag_folder"), 
    "tag_tree": ("sldb.tags.tag_tree", "tag_tree"), 
}
__all__ = ['tag_check', 'tag_evaluations', 'tag_folder', 'tag_namespaces', 'tag_tree']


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
