"""The store's derived index in SQLite (`.sldb/core/index.sqlite`), through `sldb.ports.sqlite`.

The Markdown files and `.sldb/store.yaml` are the truth; everything here is rebuilt from them
(docs/architecture/derived-store-boundary.md) and is never versioned: `.sldb/core/` is ignored
by git (it held the YAML index until 2026-12-07; what is left there is not read). The tables:

- `documents`: one row per tracked document (the `DocumentEntry`), with the file's mtime and
  size when it was indexed (stale detection) and its Merkle root over its sections;
- `records`: every other index record, by kind: `store_index` (the root and the model
  registry), `models` (a model node), `sections`, `semantic`, `edges`, `edges_model`,
  `edges_store`, `semantic_dag`;
- `derived`: named payloads a consumer derived from the index (`save_derived`/`load_derived`),
  each sealed with the generation it was derived from; saving one does not move it;
- `meta`: the schema version, `built:<store>` once the index was built from the sources, and
  `generation`, moved by every write (each row carries the generation that wrote it, `rev`).
  It starts at the database's creation time in microseconds, so a rev cached in memory never
  matches a row of a newer database that replaced a deleted one.

The rest of `sldb.store.io` still names a record by the path its YAML file used to have
(`<store>/core/documents/<Model>/<doc>.yaml`, `<cache>/sections/<Model>/<doc>.yaml`, ...):
`key_of` turns that path into the row's key, so the callers did not change. `core/` keys are
per store (the store directory's name is the scope); cache keys were already shared by every
store of the same project root and stay so.
"""

from __future__ import annotations

from sldb.store.io.index_key import Key, key_of
from sldb.store.io.index_lists import models_of_kind, names, records_in, records_of, revisions
from sldb.store.io.index_rows import delete, file_state, read, rev_of, write
from sldb.store.io.index_schema import DB_NAME, SCHEMA, SCHEMA_VERSION, db_of, db_path_of, generation, identity, next_rev
from sldb.store.io.index_whole import drop_cache_kinds, drop_store, has_store, is_built, mark_built, unprepare

__all__ = ["DB_NAME", "SCHEMA", "SCHEMA_VERSION", "Key", "db_of", "db_path_of", "delete", "drop_cache_kinds", "drop_store", "file_state",
           "generation", "has_store", "identity", "is_built", "key_of", "mark_built", "models_of_kind", "names", "next_rev", "read",
           "records_in", "records_of", "rev_of", "revisions", "unprepare", "write"]
