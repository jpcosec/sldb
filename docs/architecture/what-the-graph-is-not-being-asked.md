# What the graph is not being asked

Review, 2026-09-20. Companion to the [absorption ADR](sldb-absorbs-kgdb.md) and its networkx
amendment. Written because the suspicion was raised that sldb underuses its own graph —
*including the parts that were sldb before the fusion* — and the suspicion was right.

## The graph that exists

pron's own store, a mid-sized one:

| | |
|---|---|
| nodes | 1812 |
| edges | 16013 |
| node classes | `sldb_section` 1361, `SurfaceDoc` 271, `sldb_field` 70, `semantic_tag` 37, `SpecDoc` 15, … |
| relations | `tagged_as` 13873, `has_section` 1361, **`implements` 349**, `has_document` 316, `has_field` 70, `semantic_parent` 26, … |

## What was being asked of it, before today

`edges_from`, `edges_to`, a BFS neighborhood, and a structured query with facet and relation
filters. All of them one hop, or a walk of one named relation. The eleven traversal primitives
in `store/graph/traversal.py` had three callers in `src/` between them.

Sixteen thousand edges, and the only questions asked were about one node at a time.

## What it can be asked now

`sldb graph path | cycles | order | components | central | similar`, and the same through
`sldb.edges.graph`. On pron's store, immediately:

- **`central`** ranks `spec-11` first, `spec-14` second. That matches what those specs are — the
  addressing model and the MCP surface — and nothing in the repo said so.
- **`components --isolated --type SpecDoc`** returns exactly one: `spec-09`. It is the only spec
  no surface implements. That is a fact about the project nobody could have retrieved.
- **`cycles --relation semantic_parent`** is now part of `sldb edges check`, so a corrupt DAG is
  a check failure instead of a silent wrong answer.

## One correction: the first two are the same graph

This review first listed the semantic DAG and `tagged_as` as two findings. They are one.

A tag's dotted name **is** a path in a graph: `type.knowledge.anchor` serializes
`type -> knowledge -> anchor`. `tagged_as` is the incidence relation of that same structure.
sldb stores one graph as strings and then navigates the strings, next to a graph engine.

**A claim this section used to make, and why it was wrong.** It said the cost was visible in
pron's tag list: `type.knowledge.anchor` next to `workspace.knowledge.anchors`, seven such pairs,
"seven concepts, fourteen nodes", duplicated because a name has room for one parent. That was
read off the tag list without opening the models, and it does not survive opening them.

Both tags come from the model's own `__semantics__`, under two different keys:

```python
__semantics__ = {"type": ["knowledge", "anchor"], "workspace": ["knowledge", "anchors"]}
```

`type` says what the document **is**; `workspace` says where it is **kept**. Two axes of a
faceted classification, correlated one to one in pron and still different facts. Merging them
— making `workspace.source` a parent of `type.knowledge.spec` — would have said a spec *is a
kind of* folder, because `semantic_parent` means "is a kind of". Nothing to deduplicate.

The five colon tags (`domain:system_architecture`, `kind:software`, `impl:here`,
`system:pron`, `entity:*`) are not a second hierarchy either: pron's `docs_sync` stamps the
same four on every surface and command it generates. Inside this store they tell nothing
apart; that is pron's choice of labels, not a graph problem.

What *is* real is narrower: a tag gets exactly one parent from its name, and until the
`semantic` commands there was no way to give it another.

Once it is one graph: closure is `under(tag)` plus the `tagged_as` sources; a tag can be a kind
of more than one thing; document resemblance is the bipartite projection
of the same graph; `semantic_equivalent` stops being a separate file and is another edge; and
the colon tags stop being a second syntax.

## What is still not being asked, and should be

Three things, in order of how much is being left on the table. The first is now **half done** —
see the phase note at the end. All three are decisions, not just work.

### 1. The "semantic DAG" is the dotted names re-encoded

This is the big one, and it is about the part that was sldb long before kgdb.

`sync_semantic_dag` builds the `semantic_parent` edges from `_prefix_edges(tag)` — purely from
the dotted string. `type.knowledge.anchor` gets a parent `type.knowledge` because of its name,
not because anyone said so. Until 2026-09-20, `se.` navigation did not read those edges at all:
`semantic_children` matched by `startswith` and `get_semantic` matched the tag exactly, so
`se.type.knowledge` answered `[]` with 316 documents hanging under it. A graph of 26 edges and
37 nodes, and deleting it changed no answer.

**Half of this is now done** — the walk and the closure, see the phase note at the end. The two
readers exist; the DAG has a consumer.

What is still true: the edges are still *derived from names*, so the graph still carries no
information the strings did not carry. You cannot say `type.knowledge.anchor` is a kind of
`layer.topology` unless you rename one of them, and meaning goes on being smuggled into names.
The authoring surface now exists (`sldb semantic parent add`); what is left is using it.

### 2. `tagged_as` is 87% of the graph and was never a signal

13873 of 16013 edges. Until today nothing projected them: two documents carrying the same nine
tags had no computed relationship. `graph similar` now does the bipartite projection, but
nothing in sldb or pron *uses* it — not `find`, not pron's referent resolution, which is exactly
the place a semantic shell should be asking "what else is like this".

### 3. `find` does not rank

`sldb find` returns matches in whatever order the index yields. With centrality available over
the authored relations, the obvious thing is to rank retrieval by it: of the twelve documents
that match, the one the rest of the store leans on goes first. This is the cheapest of the
three and the one with no semantic decision attached.

## What was deliberately left alone

The hand-rolled BFS in `store/graph/{traversal,neighborhood,executor}.py`. It works, it is
tested, it has callers, and it is on the hot path of every `edges_from`. Rewriting it on
networkx would buy nothing but risk. networkx is for the questions the adjacency maps cannot
answer, not for the ones they answer well.


## Phase 1, done 2026-09-20

`se.` navigation now walks the DAG's edges (`sldb.store.semantic_dag_graph`) instead of matching
tag strings. Every edge is still derived from a name, so the answers are the same and the suite
proves it — except for one quirk the string matching had and nobody meant: it listed a child
only when that child had children of its own, so `se.layer` could not reach `layer.topology`
even though the tag existed. Leaves are navigable now.

What phase 1 buys is the door: a parent declared by hand in the DAG file, which has always been
possible to write and impossible to see, is now an edge like any other.

**Closure, same day.** `se.<tag>` now reaches the tag's whole subtree: `se.type.knowledge`
answers with its 316 documents instead of `[]` (271 surfaces, 15 specs, 13 explanations, 10
commands, 5 anchors, a projection and a readme). A glob keeps its old reading, so `se.type.*`
still matches tag by tag; only a plain tag names a subtree. `gse.` closes the same way — a
document is reachable by its own tags, by what they hang from, and by the global tags those are
declared equivalent to.

**Authoring, next day.** `sldb semantic parent add|remove`, `sldb semantic equivalent add` and
`sldb semantic show` write the DAG, journaled, with the edge index current on return. The
deduplication that was listed here is withdrawn: see the correction under "One correction".
