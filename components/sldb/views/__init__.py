"""Composed views (GD25): a `ViewDoc` with `sections` evaluated over a store.

`run_view` is the evaluation, `list_views` the catalogue (`docs/architecture/views.md`). There
is no extension point in Python: no view provider, no field derived by consumer code (DA1)."""

from importlib import import_module

# Reexportes perezosos (PEP 562): importar un submodulo de este paquete no arrastra
# los demas, asi un proceso que entra por un brick no cierra ciclos sobre modulos a
# medio inicializar (la fachada sldb.api si los carga, en su orden).

_EXPORTS = {
    "export_static_site": ("sldb.views.export_static_site", "export_static_site"), 
    "list_views": ("sldb.views.list_views", "list_views"), 
    "run_view": ("sldb.views.run_view", "run_view"), 
    "StaticSitePage": ("sldb.views.static_site_page", "StaticSitePage"), 
    "StaticSiteReport": ("sldb.views.static_site_report", "StaticSiteReport"), 
}
__all__ = ['export_static_site', 'list_views', 'run_view', 'StaticSitePage', 'StaticSiteReport']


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
