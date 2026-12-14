"""`GraphFilter`: what of the graph enters the component spec."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Iterable


@dataclass(frozen=True)
class GraphFilter:
    """What of the graph enters the spec.

    `node_types`: canonical types to keep (`document`, `model`, ...; the `sldb_` prefix is
    accepted); empty is `DEFAULT_NODE_TYPES`. `models`: only documents of these models (other
    nodes are untouched). `relations`: a whitelist that overrides `exclude_relations`, whose
    None is `DEFAULT_EXCLUDED_RELATIONS`. `drop_isolated`: drop nodes left with no edge and no
    nesting. `module_prefixes`: Python module scope (`sldb.selfdoc`); an edge or `contains`
    with an end outside it is dropped, nothing is left hanging.
    """

    node_types: Iterable[str] = ()
    models: Iterable[str] = ()
    relations: Iterable[str] = ()
    exclude_relations: Iterable[str] | None = None
    drop_isolated: bool = False
    module_prefixes: Iterable[str] = field(default_factory=tuple)
