# Roster Hash

## Related Concepts

- [Source Hash](source-hash.atom.md)
- [Content Hash](content-hash.atom.md)
- [Contract Hash](contract-hash.atom.md)
- [Model Hash](model-hash.atom.md)

## What It Is

`roster_hash` (on `ModelsIndex`) answers: **did this model's list of documents change?** —
a document added, removed, or rewritten. It is the SHA-256 of the sorted list of
`{name, source_hash, content_hash}` over the model's documents
(`hash_documents_index`/`hash_document_entries`, `components/sldb/store/hashing.py`), so it depends
only on content, never on the order documents were gathered in. It signs the list, not the
model's contract: that is the other child of `model_hash`, and keeping the two apart is
what lets a mismatch say whether documents moved or the contract did.

## Consumers

- Diagnostics (`stores check`): recomputed from the index and compared (`roster_ok`); a
  roster_only failure — every present document clean, the list incomplete — is reported as
  its own category instead of damaged documents.
- `model_hash`: it is one of the two children `model_hash` is derived from.
- The incremental roster cache (`sldb.store.documents_hash`): a write's hot path recomputes
  the roster from the changed entries instead of re-reading every document shard, keyed by
  the recorded `roster_hash` itself.
- The edge index cache keys (`sldb.store.edge_index.cache_keys.roster_state`): per model,
  name + `roster_hash`, so a document rewritten in place — text moved, no directory stat
  moved — still invalidates the edge cache. That module composes keys; the purpose of each
  hash stays here.
- The runtime cache indirectly: a moved roster moves `model_hash`, which is what the
  per-model rebuilds key on.

## Where It Lives

`ModelsIndex.roster_hash` (`components/sldb/store/models/models_index.py`), computed by
`hash_documents_index` (`components/sldb/store/hashing.py`; incremental form in
`components/sldb/store/documents_hash.py`), persisted in the model's `models` record of
`.sldb/core/index.sqlite`.
