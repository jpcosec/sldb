"""IRIs deterministas para proyectar un store de SLDB a RDF."""

from __future__ import annotations

from urllib.parse import quote, unquote

from sldb.store.graph.backend.rdf_vocab import (
    DEFAULT_PREFIXES,
    DEFAULT_STORE,
    FIELD_NS,
    MODEL_NS,
    RDF_TYPE,
    RDFS_CLASS,
    RDFS_SUBCLASS_OF,
    REL_NS,
    SKOS_BROADER,
    SKOS_EXACT_MATCH,
    STORE_PREFIX,
    TAG_NS,
    UNRESOLVED_NS,
    VOCAB_NS,
    XSD_NS,
)


def pct(text: str) -> str:
    """Codificación porcentual RFC 3986."""
    return quote(str(text), safe="-._~")


def unpct(text: str) -> str:
    """Inversa de `pct`."""
    return unquote(text)


def split_export_id(export_id: str, local_store: str = DEFAULT_STORE) -> tuple[str, str, str]:
    """`alias:Model:name`, `Model:name` o `name` -> `(store, model, name)`."""
    parts = export_id.split(":")
    if len(parts) >= 3:
        return parts[0], parts[1], ":".join(parts[2:])
    if len(parts) == 2:
        return local_store, parts[0], parts[1]
    return local_store, "", export_id


def doc_iri(export_id: str, local_store: str = DEFAULT_STORE) -> str:
    """IRI de un documento (y de su grafo nombrado)."""
    store, model, name = split_export_id(export_id, local_store)
    tail = f"{pct(model)}/{pct(name)}" if model else pct(name)
    return f"{STORE_PREFIX}{pct(store)}/doc/{tail}"


def iri_to_export_id(iri: str, local_store: str = DEFAULT_STORE) -> str | None:
    """Una IRI de documento de vuelta a `Model:name` (o `store:Model:name` si es enlazado)."""
    if not iri.startswith(STORE_PREFIX):
        return None
    store_enc, sep, tail = iri[len(STORE_PREFIX):].partition("/doc/")
    if not sep:
        return None
    modelo = tail.split("/", 1)
    nombre = f"{unpct(modelo[0])}:{unpct(modelo[1])}" if len(modelo) == 2 else unpct(modelo[0])
    return nombre if unpct(store_enc) == local_store else f"{unpct(store_enc)}:{nombre}"


def section_iri(export_id: str, section_path: str, local_store: str = DEFAULT_STORE) -> str:
    """IRI de una sección de un documento."""
    store, model, name = split_export_id(export_id, local_store)
    prefix = f"{STORE_PREFIX}{pct(store)}/sec"
    tail = f"{pct(model)}/{pct(name)}" if model else pct(name)
    return f"{prefix}/{tail}#{pct(section_path)}"


def schema_graph_iri(store_name: str = DEFAULT_STORE) -> str:
    """Grafo nombrado con la jerarquía de modelos, campos de referencia y el DAG de tags."""
    return f"{STORE_PREFIX}{pct(store_name)}/schema"


def model_iri(name: str) -> str:
    return f"{MODEL_NS}{pct(name)}"


def field_iri(name: str) -> str:
    return f"{FIELD_NS}{pct(name)}"


def rel_iri(name: str) -> str:
    return f"{REL_NS}{pct(name)}"


def tag_iri(name: str) -> str:
    return f"{TAG_NS}{pct(name)}"


def vocab_iri(term: str) -> str:
    return f"{VOCAB_NS}{pct(term)}"


def unresolved_iri(target: str, local_store: str = DEFAULT_STORE) -> str:
    """IRI para el destino de una referencia sin resolver."""
    return doc_iri(target, local_store) if ":" in target else f"{UNRESOLVED_NS}{pct(target)}"
