from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import yaml

from sldb.api.stores.store_links import store_links
from sldb.cli.commands.store import StoreCLI
from sldb.api.stores.store_context import get_store_context
from sldb.api.model_registry.model_reference import resolve_model_ref
from sldb.cli.utils import write_text
from sldb.store.export import export_semantic_payload
from sldb.store.catalog_reconcile import reconcile_catalog
from sldb.store.resolver import global_store_path


class StoresCLI:
    """Plural store surface for the redesigned CLI."""

    def __init__(self) -> None:
        self._store = StoreCLI()

    def run(self, args: Any) -> int:
        own = {"list": self.list, "semantic-export": self.semantic_export, "reconcile": self.reconcile, "declare": _declare, "build": _build, "scaffold": _scaffold, "install-package": _install_package, "rebuild-index": _merge, "merge-driver": _merge, "init-hook-check": _init_hook_check}
        if args.stores_command in own:
            return own[args.stores_command](args)
        args.store_command = args.stores_command
        return self._store.run(args)

    def reconcile(self, args: Any) -> int:
        catalog = Path(args.catalog).resolve() if args.catalog else global_store_path().resolve()
        if not catalog.exists():
            raise ValueError(f"Catalog store does not exist at {catalog}")
        report = reconcile_catalog(catalog, Path(args.path).resolve(), args.apply)
        self._print_reconcile(report, args.format)
        return 0

    def _print_reconcile(self, report: dict, encoding: str) -> None:
        if encoding == "text":
            print(f"discovered={len(report['discovered'])} missing={len(report['missing'])} stale={len(report['stale'])}")
            return
        print(self._format_payload(report, encoding).strip())

    def semantic_export(self, args: Any) -> int:
        sp, root = get_store_context(args.store, mode="readonly")
        payload = export_semantic_payload(
            sp, root, resolve_model_ref, args.pythonpath, rebuild=args.rebuild,
            command=["sldb", "stores", "semantic-export", "--format", args.format],
        )
        content = self._format_payload(payload, args.encoding)
        write_text(args.output, content)
        return 0

    def _format_payload(self, payload: Any, encoding: str) -> str:
        if encoding == "json":
            return json.dumps(payload, indent=2) + "\n"
        return yaml.safe_dump(payload, sort_keys=False, allow_unicode=True)

    def list(self, args: Any) -> int:
        sp, _root = get_store_context(args.store, mode="readonly")
        stores = store_links(sp)
        payload = {"store": str(sp), "stores": stores}
        
        if args.format in ("json", "yaml"):
            print(self._format_payload(payload, args.format).strip())
            return 0
        
        return self._print_text_list(sp, stores)

    @staticmethod
    def _link_note(item: dict[str, str]) -> str:
        if item["status"] != "ok":
            return f"  [{item['status']}: {item['resolved']}]"
        return f"  [found by name on this machine: {item['resolved']}]" if item.get("by") == "name" else ""

    def _print_text_list(self, sp: Any, stores: list[dict[str, str]]) -> int:
        if not stores:
            print(f"No federated stores linked in {sp}")
            return 0
        print(f"Federated stores in {sp}:")
        for item in stores:
            state = self._link_note(item)
            print(f"- {item['name']} -> {item['path']}{state}")
        return 0


def _declare(args: Any) -> int:
    from sldb.cli.commands.stores_build import declare_command

    return declare_command(args)


def _build(args: Any) -> int:
    from sldb.cli.commands.stores_build import build_command

    return build_command(args)


def _scaffold(args: Any) -> int:
    from sldb.cli.commands.stores_scaffold import scaffold_command

    return scaffold_command(args)


def _install_package(args: Any) -> int:
    from sldb.cli.commands.stores_install_package import install_package_command

    return install_package_command(args)


def _init_hook_check(args: Any) -> int:
    """`sldb stores init-hook-check`: what the pre-commit hook installed by `stores init` runs.

    1 (and the refusal on stderr) when a staged tracked document changed without sldb; 0 otherwise."""
    from sldb.api.stores.staged_hand_edits import hand_edit_message, staged_hand_edits

    edited = staged_hand_edits(Path(args.store).resolve() if args.store else Path.cwd() / ".sldb")
    if edited:
        print(hand_edit_message(edited), file=sys.stderr)
        return 1
    return 0


def _merge(args: Any) -> int:
    from sldb.cli.commands.stores_merge import merge_driver_command, rebuild_index_command

    return (rebuild_index_command if args.stores_command == "rebuild-index" else merge_driver_command)(args)
