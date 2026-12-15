"""La superficie marcada 'muere' sin consumidores ya no existe (fases 1 y 2).

`docs/architecture/primitive-catalog.md` §4 marca `addresses_read` y el grupo
`legacy` con sus alias, los siete `predicates_*`, `stores_migrate_hashes` y
`stores_migrate_layout` (con `sldb.api.store_is_prepared`). En la fase 1
salieron los que ningún consumidor usaba; en la fase 2, `stores
migrate-layout` y `store_is_prepared`, cuando deskops (8133c4415) y
los tests de graph_ui (fc1d618) ya los habían dejado de usar (ver
`docs/architecture/primitive-catalog-retiro.md`).
"""

from __future__ import annotations

import argparse
import importlib.util

import sldb.api
from sldb.cli.parser import build_parser

RETIRED_API = {
    "add_predicate", "check_predicates", "export_predicates", "list_predicates",
    "predicate", "remove_predicate", "sync_predicates", "migrate_store_hash_names",
    "store_is_prepared",
}
RETIRED_CLI_PREFIXES = ("predicates ", "legacy ", "stores migrate-hashes", "stores migrate-layout")
RETIRED_CLI = {"ls", "get", "glob", "raw-find", "recover", "compose"}


def _cli_leaves() -> set[str]:
    leaves: set[str] = set()

    def walk(parser: argparse.ArgumentParser, path: list[str]) -> None:
        subs = [a for a in parser._actions if isinstance(a, argparse._SubParsersAction)]
        if not subs:
            leaves.add(" ".join(path))
        for action in subs:
            for name, sub in action.choices.items():
                walk(sub, path + [name])

    walk(build_parser(), [])
    return leaves


def test_retired_api_names_are_gone():
    assert RETIRED_API.isdisjoint(sldb.api.__all__)
    assert all(not hasattr(sldb.api, name) for name in RETIRED_API)
    assert importlib.util.find_spec("sldb.api.stores.migrate_layout") is None


def test_retired_cli_leaves_are_gone():
    leaves = _cli_leaves()
    assert RETIRED_CLI.isdisjoint(leaves)
    assert not [leaf for leaf in leaves if leaf.startswith(RETIRED_CLI_PREFIXES)]


def test_kept_surfaces_stay():
    leaves = _cli_leaves()
    assert {"docs recover", "docs compose", "find"} <= leaves
