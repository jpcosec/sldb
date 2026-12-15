"""`sldb stores semantic-map A B`: the equivalence `semantic equivalent add` writes, both ways."""
from __future__ import annotations

from typing import Any

from sldb.stores.tags.semantic.dag_writes import add_semantic_equivalence


def semantic_map_store(args: Any) -> int:
    add_semantic_equivalence(args.store, args.concept_a, args.concept_b)
    add_semantic_equivalence(args.store, args.concept_b, args.concept_a)
    print(f"Mapped {args.concept_a} <-> {args.concept_b}")
    return 0
