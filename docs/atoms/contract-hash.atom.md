# Contract Hash

## Related Concepts

- [Roster Hash](roster-hash.atom.md)
- [Model Hash](model-hash.atom.md)
- [Content Hash](content-hash.atom.md)

## What It Is

`contract_hash` (on `ModelsIndex`) answers: **did the model's contract change, even though
no Markdown moved?** It is the SHA-256 (`hash_model_contract`, `components/sldb/store/hashing.py`)
of what the store derives extraction from: the field schema (name, annotation, description),
`__template__`, family, semantics, base models, `__references__`, `__containment__` and
`__compositions__` — plus `__reference_models__` only when the model declares it, so
declaring it is the only way that metadata moves the hash. A contract change means the same
text now extracts to something else; `stores check` reports it as its own category
(`contract_mutation`) and sends the reader to the model, not to the file.

## Consumers

- Diagnostics (`stores check`): recomputed from the registered class and compared
  (`contract_ok`, with a legacy-formula case reported separately).
- `model_hash`: it is one of the two children `model_hash` is derived from, alongside
  `roster_hash` — so a model node that moved can be attributed to documents or to contract.
- The runtime cache: a document's key includes the model's `contract_hash` (hashed from the
  class at read time), so a payload extracted under an older contract is never served.
- The edges shards: a shard records the `contract_hash` it was built under; a contract
  change marks it stale even when the document's own hashes did not move.
- Anchors: a target pin combines the target class's contract with its `field_hashes`
  (`docs/architecture/anchoring.md`).

## Where It Lives

`ModelsIndex.contract_hash` (`components/sldb/store/models/models_index.py`, stamped by
`stamp_model_node`), computed by `hash_model_contract` (`components/sldb/store/hashing.py`),
persisted in the model's `models` record of `.sldb/core/index.sqlite`.
