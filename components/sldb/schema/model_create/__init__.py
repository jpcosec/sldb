"""Generate a model from a JSON declaration: `sldb.api.create_model` and its helpers."""

from importlib import import_module

# Reexportes perezosos (PEP 562): importar un submodulo de este paquete no arrastra
# los demas, asi un proceso que entra por un brick no cierra ciclos sobre modulos a
# medio inicializar (la fachada sldb.api si los carga, en su orden).

_EXPORTS = {
    "DEFAULT_PACKAGE": ("sldb.schema.model_create.create_model", "DEFAULT_PACKAGE"), 
    "create_model": ("sldb.schema.model_create.create_model", "create_model"), 
    "EMPTY": ("sldb.schema.model_create.field_decl", "EMPTY"), 
    "TYPES": ("sldb.schema.model_create.field_decl", "TYPES"), 
    "FieldDecl": ("sldb.schema.model_create.field_decl", "FieldDecl"), 
    "EXAMPLES": ("sldb.schema.model_create.model_check", "EXAMPLES"), 
    "ModelCheck": ("sldb.schema.model_create.model_check", "ModelCheck"), 
    "example": ("sldb.schema.model_create.model_check", "example"), 
    "example_payload": ("sldb.schema.model_create.model_check", "example_payload"), 
    "HEADER": ("sldb.schema.model_create.model_source", "HEADER"), 
    "ModelSource": ("sldb.schema.model_create.model_source", "ModelSource"), 
}
__all__ = ['DEFAULT_PACKAGE', 'EMPTY', 'EXAMPLES', 'FieldDecl', 'HEADER', 'ModelCheck', 'ModelSource', 'TYPES', 'create_model', 'example', 'example_payload']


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
