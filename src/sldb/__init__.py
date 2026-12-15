"""sldb: structured Markdown to Pydantic and back.

The public names below are imported on first use (PEP 562), so importing a light submodule
(`sldb.resident.client`, the thin client a CLI starts with) does not load the renderer, the
extractor and pydantic.
"""

from importlib import import_module

# Migración Polylith completa salvo esta raíz: los 13 bricks viven en `components/`
# y `bases/` como porciones namespace de `sldb`, y este paquete regular es la única
# porción con `__init__.py`. Un `__init__.py` en cualquier porción tapa las demás
# (PEP 420), así que sin `extend_path` los bricks no se importarían en el checkout
# editable; en el wheel hay una sola raíz y no suma nada. Quitar este parche exige
# renunciar a los reexportes perezosos de la raíz (`from sldb import StructuredNLDoc`)
# o a `python -m sldb`: ver docs/architecture/polylith-piloto.md.
__path__ = __import__("pkgutil").extend_path(__path__, __name__)

_EXPORTS = {
    "StructuredNLDoc": "sldb.models.structured_doc",
    "AST_Handler": "sldb.core.ast",
    "TemplateExtractor": "sldb.core.template_extractor",
    "DataExtractor": "sldb.core.data_extractor",
    "SLDBRenderer": "sldb.core.renderer",
    "SLDBConfig": "sldb.core.renderer_engine.config",
    "configure": "sldb.core.renderer_engine.config",
    "get_config": "sldb.core.renderer_engine.config",
    "reset_config": "sldb.core.renderer_engine.config",
}

__all__ = [
    "StructuredNLDoc",
    "AST_Handler",
    "TemplateExtractor",
    "DataExtractor",
    "SLDBRenderer",
    "SLDBConfig",
    "configure",
    "get_config",
    "reset_config",
]


def __getattr__(name: str):
    module = _EXPORTS.get(name)
    if module is None:
        raise AttributeError(f"module 'sldb' has no attribute {name!r}")
    value = getattr(import_module(module), name)
    globals()[name] = value
    return value


def __dir__() -> list[str]:
    return sorted([*globals(), *__all__])
