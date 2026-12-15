"""The semantic DAG as something you can write to: parents beyond the name, and equivalences."""

from importlib import import_module

# Reexportes perezosos (PEP 562): importar un submodulo de este paquete no arrastra
# los demas, asi un proceso que entra por un brick no cierra ciclos sobre modulos a
# medio inicializar (la fachada sldb.api si los carga, en su orden).

_EXPORTS = {
    "add_semantic_equivalence": ("sldb.tags.semantic.dag_writes", "add_semantic_equivalence"), 
    "add_semantic_parent": ("sldb.tags.semantic.dag_writes", "add_semantic_parent"), 
    "remove_semantic_parent": ("sldb.tags.semantic.dag_writes", "remove_semantic_parent"), 
    "semantic_tag": ("sldb.tags.semantic.dag_reads", "semantic_tag"), 
}
__all__ = ['add_semantic_equivalence', 'add_semantic_parent', 'remove_semantic_parent', 'semantic_tag']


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
