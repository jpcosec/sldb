# Model Hash

## Related Concepts

- [Roster Hash](roster-hash.atom.md)
- [Contract Hash](contract-hash.atom.md)
- [Store Hash](store-hash.atom.md)

## What It Is

`model_hash` (on `ModelsIndex`) answers: **did anything of this model change — its document
roster or its contract?** It is derived, never signed from content directly: the SHA-256 of
`{roster_hash, contract_hash}` (`hash_model_layer`, `components/sldb/store/hashing.py`), with both
children persisted next to it so a node that disagrees can be attributed to one of them — a
bare "the hash moved" cannot tell an edited document from a changed contract. Readers still
accept the older single-letter alias; writers only write `model_hash`.

## Consumers

- `store_hash`: the store root signs `[{name, model_hash}]` over every registered model.
- The runtime cache signature: `store_hash` plus every model's `model_hash` says whether
  the whole store must be re-read (`sldb.store.runtime_cache_signature`).
- The per-model built cache (`sldb.store.built_cache.model_key`): `model_hash` plus the
  model's version and semantics keys each model's derived results (semantic contribution,
  sections), so a rebuild walks only models whose key moved.
- The edge index cache key (`sldb.store.edge_index.cache_keys.edge_cache_key`): docs,
  version, semantics, ref and rules under one model key.
- Diagnostics, indirectly: `roster_ok`/`contract_ok` explain which child moved it.

## Where It Lives

`ModelsIndex.model_hash` (`components/sldb/store/models/models_index.py`), computed by
`hash_model_layer` (`components/sldb/store/hashing.py`) when the model node is stamped, persisted
in the model's `models` record of `.sldb/core/index.sqlite`. The edge index's own cache
keys are composed in `sldb.store.edge_index.cache_keys`; the purpose of the hashes they
compose is stated in these atoms, not there.
