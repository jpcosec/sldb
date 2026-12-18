"""One store's part of a composed edge index, kept between compositions and brought current by
the rows that moved: the store's edges records are listed with their revs (one query, no data)
and only a record whose rev moved is parsed, qualified and stamped again. A linked store whose
index generation did not move is not read at all, so a write to the calling store never makes
its linked stores be composed again (`layered_compose`).

The parts are the contributions `shard_reading.read_store_contributions` reads, in its order
(the store's shard, then per model by name its model shard and its documents' by name); each
part keeps its record's rev, the nodes as read (qualified for a linked store), the same nodes
stamped with the `source` facet, and its edges."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable

from sldb.store.edge_index.layer_part import Part  # noqa: F401 - re-exported
from sldb.store.edge_index.layer_reading import LayerRows, documents_state, live_facts_of, stale_of
from sldb.store.edge_index.resolve_context import is_special
from sldb.store.io import load_store_index
from sldb.store.models import DocEdges, EdgeContribution, ModelEdges
from sldb.store.edge_index.node_id_parts import is_document

STORE_KIND, MODEL_KIND, DOC_KIND = "edges_store", "edges_model", "edges"


@dataclass
class StoreLayer:
    """`path` the store's `.sldb`, `name` its link name (None for the calling store)."""

    path: Path
    name: str | None
    exclude_tags: frozenset[str]
    qualify: Callable  # federation.qualify, handed in (it lives in an outer axis)
    signature: tuple | None = None
    parts: list[Part] = field(default_factory=list)
    stale: list[str] = field(default_factory=list)
    fields: list[tuple[str, list[str]]] = field(default_factory=list)
    facts: list[dict[str, Any]] = field(default_factory=list)
    models: tuple[tuple[str, str], ...] = ()
    origins: dict[str, str] = field(default_factory=dict)  # inherited model -> owner store (AD05)
    source: dict[str, Any] = field(default_factory=dict)
    version: int = 0

    def refresh(self, signature: tuple) -> int:
        """Bring the layer to `signature` (`shard_signature.shards_signature`); its `version`,
        which moves each time the layer is read again (it may be shared by compositions)."""
        if signature == self.signature:
            return self.version
        self._read_models()
        # No `hash_a` here: every write moves the store's root, and a root stamped on each node
        # made every write restamp every node of the store (the root is the store node's).
        self.source = {"generated_from": "sldb.store.edge_index", "store_path": str(self.path)}
        self._refresh_parts()
        self.signature, self.version = signature, self.version + 1
        return self.version

    def _read_models(self) -> None:
        """The store's models, and the owner of each one it inherits (AD05): a part read under
        other owners is read again."""
        models = load_store_index(self.path, copy=False).models
        self.models = tuple((m.name, m.model_ref) for m in models)
        origins = {m.name: m.origin for m in models if m.origin}
        self.parts, self.origins = (self.parts if origins == self.origins else []), origins

    def _refresh_parts(self) -> None:
        """The parts at their current revs (known ones kept), and what derives from them."""
        rows = LayerRows(self.path)
        known = {p.key: p for p in self.parts}
        self.parts = [self._part(key, rev, rows, known.get(key)) for key, rev in rows.wanted(sorted(n for n, _ in self.models))]
        self._derive()

    def _part(self, key: tuple[str, str, str], rev: int, rows: LayerRows, known: Part | None) -> Part:
        """The part at `rev`: the known one restamped when only the store's hash moved, else read."""
        if known is not None and known.rev == rev:
            return known if known.nodes[:1] and known.nodes[0].facets.get("source") == self.source else self._stamped(known)
        shard = rows.shard(key, rev)
        part = _filtered(shard, self.exclude_tags) if key[0] == DOC_KIND else shard
        qualified = self.qualify(part, self.name, self.origins)
        return self._stamped(Part(key, rev, shard, list(qualified.nodes), [], list(qualified.edges), [], []))

    def _stamped(self, part: Part) -> Part:
        source = self.source
        nodes = [n.model_copy(update={"facets": {**n.facets, "source": source}}) for n in part.raw]
        documents = [n for n in nodes if is_document(n.id)]
        return Part(part.key, part.rev, part.shard, part.raw, nodes, part.edges, [n for n in nodes if is_special(n)], documents)

    def _derive(self) -> None:
        """What the store says besides its parts: its stale documents, its models' projected
        fields, the facts `live_stale` checks."""
        docs: dict[str, list[DocEdges]] = {}
        for p in self.parts:
            if p.key[0] == DOC_KIND:
                docs.setdefault(p.key[1], []).append(p.shard)
        state = documents_state(self.path)
        prefix = f"{self.name}:" if self.name else ""
        self.stale = [prefix + e for e in stale_of(self.path, [m for m, _ in sorted(self.models)], docs, state, mark=self.name is None)]
        self.fields = [(p.shard.model_name, p.shard.projected_fields) for p in self.parts if isinstance(p.shard, ModelEdges)]
        self.facts = live_facts_of(self.models, docs, state)


def _filtered(shard: DocEdges, exclude_tags: frozenset[str]) -> EdgeContribution:
    """The index holds everything; leaving a tag out (pron's ledger) is the reader's choice."""
    if not exclude_tags.intersection(shard.semantic_tags):
        return shard
    return EdgeContribution(nodes=[n for n in shard.nodes if n.node_type == "semantic_tag"])
