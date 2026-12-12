# Runtime Cache

## Related Concepts

- [Store](store.atom.md)
- [Tracked Document](tracked-document.atom.md)
- [Address Space](address-space.atom.md)

## What It Is

The runtime cache is how sldb reads a store once per change instead of once per query, using the store hashes as the Merkle tree they are (each hash's purpose and consumers are stated in its own atom: [store hash](store-hash.atom.md), [model hash](model-hash.atom.md), [source hash](source-hash.atom.md)). `store_hash` says whether anything changed, a model's `model_hash` whether that model did, a document's `source_hash` whether that document did; a read descends only where a hash moved; the leaves are also stat-ed (no reads) so Markdown edited by hand is seen before `stores update` moves its hash, and `SLDB_TRUST_CHAIN=1` skips that sweep for a store only written through sldb. The index records of `.sldb/core/index.sqlite` are parsed once per row revision and returned as copies; the extracted documents are kept whole-store (by the signature `store_hash` + every `model_hash`, plus the leaf sweep) and per document (by store path, its leaf `(path, source_hash[, mtime, size])`, the model's `contract_hash`, and store and model name) in memory, mirrored in the user's cache dir (`$XDG_CACHE_HOME/sldb`, fallback `~/.cache/sldb`) under `runtime-cache-extracted/<hash of store path>.json` so a new process skips extraction; each model's semantic contribution and sections are remembered by its `model_key` (`model_hash` plus version and semantics) in `runtime-cache-built/<hash of store path>.json` so a rebuild walks only models whose documents moved. A save that changes nothing leaves its file alone. Every write through sldb moves the hashes from the leaf up, so the next read sees exactly what changed; the rebuilds keyed by `model_hash` see a hand edit once `stores update` rehashes it. Both cache files are derived: delete them freely and keep them out of git.

## Where It Lives

`sldb.store.runtime_cache` (memory), `sldb.store.runtime_cache_disk` (payload file), `sldb.store.built_cache` (per-model file), `sldb.store.user_cache` (where those two files live, in the user's cache dir), `sldb.store.io` (indexes), `sldb.store.semantic`, `sldb.store.semantic_doc_tags` and `sldb.store.section_rebuild` (rebuilds by `model_hash`), `sldb.cli.commands.store_update` (field hashes only for changed text), `sldb.store.migration` (no rewrite of a canonical layout).
