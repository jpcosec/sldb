"""Ranked retrieval over a store: the corpus, its entries, hits and the projection a
consumer declares."""

from importlib import import_module

# Reexportes perezosos (PEP 562): importar un submodulo de este paquete no arrastra
# los demas, asi un proceso que entra por un brick no cierra ciclos sobre modulos a
# medio inicializar (la fachada sldb.api si los carga, en su orden).

_EXPORTS = {
    "Corpus": ("sldb.stores.corpus.corpus", "Corpus"), 
    "CorpusAudit": ("sldb.stores.corpus.corpus_audit", "CorpusAudit"), 
    "export_id": ("sldb.stores.corpus.corpus_entries", "export_id"), 
    "CorpusEntry": ("sldb.stores.corpus.corpus_entry", "CorpusEntry"), 
    "FieldEntry": ("sldb.stores.corpus.field_entry", "FieldEntry"), 
    "FieldHit": ("sldb.stores.corpus.field_hit", "FieldHit"), 
    "DEFAULT_EXCLUDED_FIELDS": ("sldb.stores.corpus.field_projection", "DEFAULT_EXCLUDED_FIELDS"), 
    "FieldProjection": ("sldb.stores.corpus.field_projection", "FieldProjection"), 
    "default_field_text": ("sldb.stores.corpus.field_projection", "default_field_text"), 
    "field_id": ("sldb.stores.corpus.field_projection", "field_id"), 
    "split_field_id": ("sldb.stores.corpus.field_projection", "split_field_id"), 
    "Hit": ("sldb.stores.corpus.hit", "Hit"), 
    "IndexProjection": ("sldb.stores.corpus.index_projection", "IndexProjection"), 
    "fields_text": ("sldb.stores.corpus.index_projection", "fields_text"), 
    "summary_text": ("sldb.stores.corpus.index_projection", "summary_text"), 
}
__all__ = ['Corpus', 'CorpusAudit', 'CorpusEntry', 'DEFAULT_EXCLUDED_FIELDS', 'FieldEntry', 'FieldHit', 'FieldProjection', 'Hit', 'IndexProjection', 'default_field_text', 'export_id', 'field_id', 'fields_text', 'split_field_id', 'summary_text']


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
