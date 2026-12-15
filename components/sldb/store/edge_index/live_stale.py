"""What the shards cannot say about themselves (inbox 20261102-065705): a Markdown file edited
from outside sldb (its text no longer hashes to the `source_hash` its shard was built from) and
a model whose contract moved (its fields or declared reference names: a new `__references__`
entry moves no document hash). Checked on every read of the index, not kept with the composed
index: neither moves a shard file.

Reading the index opens as little as it can (SEGURIDAD, inbox 9c9dac6b): a tracked path that
resolves outside the project root, or is a symlink, is never opened (`source_read.unreadable_reason`): its
document counts as moved, and `stores check` names why. A file whose `lstat` still matches the
`source_stat` its shard was built with is not opened either; only a file whose stat moved is
read and hashed (and its hash kept, per process, while its stat holds)."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Callable

from sldb.ports.command_scope import remembered
from sldb.store.edge_index.file_probe import FileProbe
from sldb.store.edge_index.live_facts import live_facts  # noqa: F401 - re-exported
from sldb.store.hashing import hash_text
from sldb.store.source_read import read_source_text
from sldb.store.layout import project_root
from sldb.ports.process_caches import register_process_cache
from sldb.ports.bounded_cache import BoundedCache

#: (model_ref, the store's project root) -> the model class, or None when it cannot be loaded.
ModelTypeOf = Callable[[str, Path], Any]
_FILE_HASHES = register_process_cache("store.edge_index.live_stale._FILE_HASHES", BoundedCache(max_entries=8192), by_project_root=True)


def live_stale(store_path: Path, model_type_of: ModelTypeOf | None) -> list[str]:
    """Export ids whose file or model contract moved since their shard was built. Without
    `model_type_of` the contract is not compared (the store alone cannot import a class)."""
    return stale_of_facts(store_path, live_facts(store_path), model_type_of)


def stale_of_facts(store_path: Path, facts: list[dict[str, Any]], model_type_of: ModelTypeOf | None) -> list[str]:
    """`live_stale` over facts: the files' stats now, and the models' contracts now; inside a
    command scope (`sldb.ports.command_scope`), once per command and index generation."""
    from sldb.store.io import index_db

    key = (str(store_path), id(facts), model_type_of, index_db.generation(store_path))
    return list(remembered("live_stale", key, lambda: (facts, _stale_of_facts(store_path, facts, model_type_of)))[1])


def _stale_of_facts(store_path: Path, facts: list[dict[str, Any]], model_type_of: ModelTypeOf | None) -> list[str]:
    from sldb.store.io import index_documents

    root = project_root(store_path)
    probe, stale = FileProbe(root), []
    cached = index_documents.cached_file_states(store_path)
    for fact in facts:
        signature = _signature(fact["model_ref"], root, model_type_of)
        stale += [f"{fact['model']}:{d[0]}" for d in fact["docs"] if _moved(d, probe, signature, cached.get((fact["model"], d[0])))]
    return stale


def _signature(model_ref: str, root: Path, model_type_of: ModelTypeOf | None) -> str | None:
    from sldb.store.model_contract import contract_signature

    return None if model_type_of is None else contract_signature(model_type_of(model_ref, root))


def _moved(doc: list[Any], probe: FileProbe, signature: str | None, cached: tuple[int, int, str] | None = None) -> bool:
    name, rel, stat, source_hash, has_node, node_signature = doc
    path, current_stat, unreadable = probe.state(rel)
    # The fact's stat can be older than the stat a read already verified unchanged and kept
    # in `.sldb_cache/` (facts are also read back from the composed disk cache, written
    # before that verification): when the file still has the cached stat and the cached
    # hash is this fact's, the text is the one the shard was built from — do not open it.
    verified = current_stat is not None and cached == (current_stat[0], current_stat[1], source_hash)
    if unreadable or (not verified and _text_moved(stat, source_hash, path, current_stat)):
        return True
    return signature is not None and has_node and node_signature != signature


def _text_moved(shard_stat: list[int] | None, source_hash: str, path: Path, current_stat: list[int] | None) -> bool:
    """Whether the file's text left the shard's `source_hash`; read only when its stat moved."""
    if current_stat is None:
        return False  # missing: the shard reader and `stores check` name it, as before
    if shard_stat is not None and shard_stat == current_stat:
        return False
    current = _file_hash(path, current_stat)
    return current is not None and current != source_hash


def _file_hash(path: Path, current_stat: list[int]) -> str | None:
    """The file's source_hash as sldb computes it on track; None when it cannot be read."""
    key = (current_stat[0], current_stat[1])
    hit = _FILE_HASHES.get(str(path))
    if hit is None or hit[0] != key:
        try:
            hit = _FILE_HASHES[str(path)] = (key, hash_text(read_source_text(path)))
        except (OSError, UnicodeDecodeError):
            return None
    return hit[1]
