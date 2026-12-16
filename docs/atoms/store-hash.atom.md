# Store Hash

## Related Concepts

- [Model Hash](model-hash.atom.md)
- [Store](store.atom.md)
- [Runtime Cache](runtime-cache.atom.md)

## What It Is

`store_hash` (on `StoreIndex`) answers: **did anything in the whole store change — a model
node moved, or the set of models changed?** It is the SHA-256 of `[{name, model_hash}]` over
every registered model (`hash_models_layer`, `components/sldb/store/hashing.py`): the root of the
tree that `source_hash`/`content_hash` (per document), `field_hashes` (per field),
`roster_hash` and `contract_hash` (per model) feed from below. Every write through sldb
moves it by cascading from the leaf up, so it is the cheapest possible "the store changed"
signal. Readers still accept the older single-letter alias; writers only write `store_hash`.

## Consumers

- Diagnostics (`stores check`): recomputed from the model nodes and compared (`root_ok`); a
  stale root is an alert naming the moved node, not a damaged document.
- The runtime cache signature: the first component of the whole-store key, so a moved root
  reloads the store instead of serving the previous read.
- Write preconditions: `StoreFingerprint.store_hash` is the atomic precondition
  `expected_store_hash=` checks (under the store lock) in `apply_batch` and the transaction
  API — a caller writes only against the store it read.
- The semantic export emits it under both its semantic name and the older alias: that pair
  is a frozen v1 contract, not a second hash.

## Where It Lives

`StoreIndex.store_hash` (`components/sldb/store/models/store_index.py`), recomputed by
`cascade_store_hash` (`components/sldb/store/ops.py`) at the end of a write, persisted in the
`store_index` record of `.sldb/core/index.sqlite`.
