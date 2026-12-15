"""Named derived payloads in the store's SQLite index, stamped with its generation.

A consumer that derived something from the index (a graph snapshot, a report) keeps it here
under a name instead of as a loose file, and reads it back only while the generation it was
derived from is still current. Saving one does not move the generation: it changes nothing
of what was indexed, so several derived payloads sealed at the same generation coexist.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from sldb.store.io import index_db
from sldb.stores.index_generation import index_generation
from sldb.stores.store_argument import store_path_of


def save_derived(store: str | Path | Any, name: str, payload: Any) -> None:
    """Store the JSON-serializable `payload` under `name`, sealed with the index's current
    generation (preparing the index first when it was not built)."""
    if not name:
        raise ValueError("a derived payload needs a name")
    text = json.dumps(payload, sort_keys=True, ensure_ascii=False)
    store_path = store_path_of(store)
    index_generation(store_path)
    db = index_db.db_of(store_path, create=True)
    with db.transaction():
        generation = db.one("SELECT value FROM meta WHERE key = 'generation'")[0]
        db.write("INSERT OR REPLACE INTO derived (name, generation, payload) VALUES (?,?,?)", (name, int(generation), text))


def load_derived(store: str | Path | Any, name: str) -> Any | None:
    """The payload stored under `name`, or None when there is none or the generation moved
    since it was saved (the index it was derived from is no longer the current one)."""
    store_path = store_path_of(store)
    if not index_db.db_path_of(store_path).is_file():
        return None
    row = index_db.db_of(store_path).one("SELECT generation, payload FROM derived WHERE name=?", (name,))
    return json.loads(row[1]) if row is not None and row[0] == index_db.generation(store_path) else None
