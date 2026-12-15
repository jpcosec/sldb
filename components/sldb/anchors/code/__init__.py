"""Code facts as a public API: what `sldb.code` reads from Python, TS, TSX, JS, JSX and SQL.

`code_facts(root, paths=None)` returns `{"facts": [...], "skipped": [...]}`. `paths` (relative to
`root`, files or directories; `None` is the whole tree) is checked before anything is scanned: an
absolute path, one outside `root` or one that does not exist raises `ValueError` naming it, and a
repeated path counts once. A directory expands like `sldb.code.files.find_files` (no
`node_modules`, no `__pycache__`). Each fact has the shape of `sldb.code.facts.fact`: `path`
relative to `root` with `/`, `span` `{"start_line", "end_line"}` (1-based, inclusive) and
`source_hash` `"sha256:<hex>"` of the file's bytes, both as the readers give them; a fact without
them is a reader bug and raises `RuntimeError`. Facts come by path, then by position in the file,
with the ids of `scan_tree`. A file that parses with errors keeps its facts (`has_error` or
`parse_errors`, as its reader says); `skipped` lists, sorted, only the files without an installed
grammar (or with no grammar at all)."""

from importlib import import_module

# Reexportes perezosos (PEP 562): importar un submodulo de este paquete no arrastra
# los demas, asi un proceso que entra por un brick no cierra ciclos sobre modulos a
# medio inicializar (la fachada sldb.api si los carga, en su orden).

_EXPORTS = {
    "code_facts": ("sldb.anchors.code.code_facts", "code_facts"), 
}
__all__ = ['code_facts']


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
