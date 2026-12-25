"""Deterministic RDF IRIs and prefixes for projecting an SLDB store."""

from __future__ import annotations

from urllib.parse import quote, unquote

DEFAULT_STORE = "local"
STORE_PREFIX = "urn:sldb:store:"
RDF_NS = "http://www.w3.org/1999/02/22-rdf-syntax-ns#"
RDFS_NS = "http://www.w3.org/2000/01/rdf-schema#"
SKOS_NS = "http://www.w3.org/2004/02/skos/core#"
XSD_NS = "http://www.w3.org/2001/XMLSchema#"
VOCAB_NS = "urn:sldb:vocab:"
MODEL_NS = "urn:sldb:model/"
FIELD_NS = "urn:sldb:field/"
REL_NS = "urn:sldb:rel/"
TAG_NS = "urn:sldb:tag/"
UNRESOLVED_NS = "urn:sldb:unresolved/"

RDF_TYPE = f"{RDF_NS}type"
RDFS_CLASS = f"{RDFS_NS}Class"
RDFS_SUBCLASS_OF = f"{RDFS_NS}subClassOf"
SKOS_BROADER = f"{SKOS_NS}broader"
SKOS_EXACT_MATCH = f"{SKOS_NS}exactMatch"

DEFAULT_PREFIXES = (
    f"PREFIX rdf: <{RDF_NS}>\n"
    f"PREFIX rdfs: <{RDFS_NS}>\n"
    f"PREFIX skos: <{SKOS_NS}>\n"
    f"PREFIX xsd: <{XSD_NS}>\n"
    f"PREFIX s: <{VOCAB_NS}>\n"
    f"PREFIX m: <{MODEL_NS}>\n"
    f"PREFIX f: <{FIELD_NS}>\n"
    f"PREFIX r: <{REL_NS}>\n"
    f"PREFIX tag: <{TAG_NS}>\n"
)


def pct(text: str) -> str:
    """RFC 3986 percent-encoding compatible with `kimun.lib.rdf.iri/pct`."""
    return quote(str(text), safe="-._~")


def unpct(text: str) -> str:
    """Inverse of `pct`."""
    return unquote(text)


def split_export_id(export_id: str, local_store: str = DEFAULT_STORE) -> tuple[str, str, str]:
    """Split `alias:Model:name`, `Model:name` or bare `name` into `(store, model, name)`."""
    parts = export_id.split(":")
    if len(parts) >= 3:
        return parts[0], parts[1], ":".join(parts[2:])
    if len(parts) == 2:
        return local_store, parts[0], parts[1]
    return local_store, "", export_id


def doc_iri(export_id: str, local_store: str = DEFAULT_STORE) -> str:
    """IRI (and named graph IRI) of a document export id."""
    store, model, name = split_export_id(export_id, local_store)
    if model:
        return f"{STORE_PREFIX}{pct(store)}/doc/{pct(model)}/{pct(name)}"
    return f"{STORE_PREFIX}{pct(store)}/doc/{pct(name)}"


def iri_to_export_id(iri: str, local_store: str = DEFAULT_STORE) -> str | None:
    """Map a document IRI back to `Model:name` (local) or `store:Model:name` (linked)."""
    if not iri.startswith(STORE_PREFIX):
        return None
    rest = iri[len(STORE_PREFIX) :]
    store_enc, sep, tail = rest.partition("/doc/")
    if not sep:
        return None
    store = unpct(store_enc)
    parts = tail.split("/", 1)
    model_and_name = f"{unpct(parts[0])}:{unpct(parts[1])}" if len(parts) == 2 else unpct(parts[0])
    return model_and_name if store == local_store else f"{store}:{model_and_name}"


def section_iri(export_id: str, section_path: str, local_store: str = DEFAULT_STORE) -> str:
    """IRI of a document section."""
    store, model, name = split_export_id(export_id, local_store)
    prefix = f"{STORE_PREFIX}{pct(store)}/sec"
    if model:
        return f"{prefix}/{pct(model)}/{pct(name)}#{pct(section_path)}"
    return f"{prefix}/{pct(name)}#{pct(section_path)}"


def schema_graph_iri(store_name: str = DEFAULT_STORE) -> str:
    """Named graph IRI holding model hierarchy, reference declarations and tag DAG."""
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
    """IRI for an unresolved reference target (resolved if it looks like an export id)."""
    return doc_iri(target, local_store) if ":" in target else f"{UNRESOLVED_NS}{pct(target)}"
