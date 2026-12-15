"""sldb: structured Markdown to Pydantic and back.

The public names below are imported on first use (PEP 562), so importing a light submodule
(`sldb.resident.client`, the thin client a CLI starts with) does not load the renderer, the
extractor and pydantic.
"""

from importlib import import_module

# Piloto Polylith (tema loose): `sldb` vive en tres raíces —`src/`, `components/` y
# `bases/`— y este paquete regular solo ve la primera. `extend_path` suma las porciones
# `sldb/` que haya en el resto del `sys.path`, para que `sldb.ports` y `sldb.cli` se
# importen igual en el checkout y en el wheel instalado (una sola raíz ahí: no suma nada).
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
