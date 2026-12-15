"""La superficie marcada 'muere' sin consumidores ya no existe (fase 1 del retiro).

`docs/architecture/primitive-catalog.md` §4 marca `addresses_read` y el grupo
`legacy` con sus alias, los siete `predicates_*` y `stores_migrate_hashes`.
Ningún consumidor del workspace los usaba en código ni tests (ver
`docs/architecture/primitive-catalog-retiro.md`), así que salen de `sldb.api`
y de la CLI. `stores migrate-layout` y `sldb.api.store_is_prepared` quedan:
deskops nombra el primero y graph_ui usa el segundo en sus tests.
"""

from __future__ import annotations

import argparse

import sldb.api
from sldb.cli.parser import build_parser

RETIRED_API = {
    "add_predicate", "check_predicates", "export_predicates", "list_predicates",
    "predicate", "remove_predicate", "sync_predicates", "migrate_store_hash_names",
}
RETIRED_CLI_PREFIXES = ("predicates ", "legacy ", "stores migrate-hashes")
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


def test_retired_cli_leaves_are_gone():
    leaves = _cli_leaves()
    assert RETIRED_CLI.isdisjoint(leaves)
    assert not [leaf for leaf in leaves if leaf.startswith(RETIRED_CLI_PREFIXES)]


def test_kept_surfaces_stay():
    leaves = _cli_leaves()
    assert "store_is_prepared" in sldb.api.__all__
    assert {"stores migrate-layout", "docs recover", "docs compose", "find"} <= leaves
