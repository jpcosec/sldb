"""Resolving a meaning: the canonical structural addresses of every document that carries the
tag or a tag below it (and their equivalents), read from the semantic index and the DAG."""

from __future__ import annotations

from pathlib import Path

from sldb.stores.tags.tag_reach import tag_reach
from sldb.store.address import Address
from sldb.store.address_format import format_address
from sldb.store.io import load_semantic_dag
from sldb.store.io.semantic_index import SemanticIndexIO


def resolve_semantic(store_path: Path, address: Address) -> list[str]:
    """Sorted addresses of what carries the meaning; the root `se` lists the top-level segments."""
    dag, index = load_semantic_dag(store_path), SemanticIndexIO.load(store_path)
    known = set(index.tags) | {node.id for node in dag.nodes}
    if address.tag is None:
        return sorted({tag.split(".")[0] for tag in known})
    roots = [t for t in known if _matches(address.tag, t)] if address.is_pattern else [address.tag]
    reach = {t for root in roots for t in tag_reach(dag, root)}
    carriers = {(rec.model, name) for name, rec in index.documents.items() if reach & set(rec.tags)}
    return sorted(format_address(Address(store=address.store, model=m, document=n)) for m, n in carriers)


def _matches(pattern: str, tag: str) -> bool:
    want, have = pattern.split("."), tag.split(".")
    if want[-1] == "**":
        return len(have) > len(want) - 1 and _segments(want[:-1], have[: len(want) - 1])
    return len(want) == len(have) and _segments(want, have)


def _segments(want: list[str], have: list[str]) -> bool:
    return all(w == "*" or w == h for w, h in zip(want, have, strict=True))
