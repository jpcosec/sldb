"""Rules (GO06): the RuleDoc documents of a store, evaluated with the predicate language.

`rules_check` turns the failures into core `Finding`s; `rules_explain` returns one eval finding;
`refuse_unknown_family` is what writing a RuleDoc checks against the store. GO08 evaluates
them when they are due: `on_write` in `save_document_payload`, `on_transition` in
`edges_holding`/`edges_blocked` (`transition_findings`) and `on_check` in `stores check`
(`on_check_findings`, incremental over `.sldb_cache/rules`) (docs/architecture/rules.md)."""

from importlib import import_module

# Reexportes perezosos (PEP 562): importar un submodulo de este paquete no arrastra
# los demas, asi un proceso que entra por un brick no cierra ciclos sobre modulos a
# medio inicializar (la fachada sldb.api si los carga, en su orden).

_EXPORTS = {
    "refuse_unknown_family": ("sldb.rules.rule_writes", "refuse_unknown_family"), 
    "rules_check": ("sldb.rules.rules_check", "rules_check"), 
    "explain_exit": ("sldb.rules.rules_explain", "explain_exit"), 
    "rules_explain": ("sldb.rules.rules_explain", "rules_explain"), 
    "on_check_findings": ("sldb.rules.rules_on_check", "on_check_findings"), 
    "rules_on_check": ("sldb.rules.rules_on_check", "rules_on_check"), 
    "transition_findings": ("sldb.rules.rules_on_transition", "transition_findings"), 
}
__all__ = ['explain_exit', 'on_check_findings', 'refuse_unknown_family', 'rules_check', 'rules_explain', 'rules_on_check', 'transition_findings']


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
