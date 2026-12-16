"""One authored edge, declared as an sldb document."""

from __future__ import annotations

from typing import Any

from pydantic import Field, field_validator

from sldb.models.structured_doc import StructuredNLDoc
from sldb.models.transition_attributes import check_transition_attributes


class RelationDoc(StructuredNLDoc):
    """One authored edge source -> target of a given relation type.

    Content-blind: it carries ids and a type token, never the content of its
    endpoints. It is a document of the store; the edge index turns it into an
    edge and validates it against its RelationTypeDoc. It is not itself a node
    of the index.
    """

    __family__ = "relation"
    __semantics__ = {
        "type": ["relation", "instance"],
        "layer": ["topology"],
    }
    # Metadatos de grafo para las UIs (misma convención que los modelos de
    # deskops): estos campos guardan ids de otros documentos.
    __references__ = ["source_id", "target_id"]
    __template__ = """---
source_id: ⸢rev•source_id⸥
target_id: ⸢rev•target_id⸥
relation_type: ⸢rev•relation_type⸥
condition: ⸢rev•condition⸥
attributes: ⸢rev,dict•attributes⸥
---

# ⸢rev•title⸥

## Notes

⸢rev,markdown•notes⸥
""".strip()

    title: str = Field(description="Relation instance title shown as the H1 heading.")
    source_id: str = Field(
        description="The source end: an export id Model:name (store:Model:name for a linked store), any structural address inside a document (st/Model/name/field, st/Model/name#section: the edge ends at the document and keeps the path), or file:<path> for a versioned file, which is an endpoint of its own and not a tracked document."
    )
    target_id: str = Field(
        description="The target end: an export id Model:name (store:Model:name for a linked store), any structural address inside a document (st/Model/name/field, st/Model/name#section: the edge ends at the document and keeps the path), or file:<path> for a versioned file, which is an endpoint of its own and not a tracked document."
    )
    relation_type: str = Field(
        description="Vocabulary token naming the relation type; must match a tracked RelationTypeDoc name."
    )
    condition: str = Field(
        default="",
        description="sldb --where predicate for this edge only; empty inherits the type's condition.",
    )
    notes: str = Field(
        default="",
        description="Optional markdown notes about this specific authored edge.",
    )
    attributes: dict[str, Any] = Field(
        default_factory=dict,
        description="Free attributes of this edge (a multiplicity, a role, a transition's action); copied to the index edge's metadata as `attributes`. A transition's `sets` (field -> scalar or list of scalars written on the subject) and `terminal` (boolean) follow the convention of docs/architecture/edges.md.",
    )

    @field_validator("attributes", mode="before")
    @classmethod
    def _absent_is_empty(cls, value: Any) -> Any:
        """A RelationDoc written before `attributes` existed has no such key: it has none."""
        return {} if value is None else value

    @field_validator("attributes", mode="after")
    @classmethod
    def _transition_convention(cls, value: dict[str, Any]) -> dict[str, Any]:
        """`sets` and `terminal`, when present, follow the transition convention (transition_attributes)."""
        return check_transition_attributes(value)
