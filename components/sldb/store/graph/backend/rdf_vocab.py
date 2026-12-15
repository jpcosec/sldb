"""Vocabulario RDF (namespaces e IRIs) para proyectar un store de SLDB."""

from __future__ import annotations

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
_PREFIX_LINES = (
    f"PREFIX rdf: <{RDF_NS}>", f"PREFIX rdfs: <{RDFS_NS}>", f"PREFIX skos: <{SKOS_NS}>",
    f"PREFIX xsd: <{XSD_NS}>", f"PREFIX s: <{VOCAB_NS}>", f"PREFIX m: <{MODEL_NS}>",
    f"PREFIX f: <{FIELD_NS}>", f"PREFIX r: <{REL_NS}>", f"PREFIX tag: <{TAG_NS}>",
)
DEFAULT_PREFIXES = "\n".join(_PREFIX_LINES) + "\n"
