"""`sldb predicates ...`: CLI adapter over the predicate operations of `sldb.api.predicates`."""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import yaml

from sldb.api import predicates as ops
from sldb.api.stores.open_store import open_store
from sldb.core.exceptions import SLDBStoreError


class PredicatesCLI:
    """Manage store-backed predicate definitions used by document links."""

    def run(self, args: Any) -> int:
        cmds = {"add": self.add, "list": self.list, "show": self.show, "validate": self.validate, "remove": self.remove, "sync": self.sync, "export": self.export}
        if args.predicates_command not in cmds:
            raise SLDBStoreError(f"Unknown command: {args.predicates_command}")
        return cmds[args.predicates_command](args)

    def _fmt(self, data: Any, fmt: str) -> bool:
        if fmt not in ("json", "yaml"): return False
        print(json.dumps(data, indent=2) if fmt == "json" else yaml.safe_dump(data, sort_keys=False))
        return True

    def add(self, args: Any) -> int:
        entry = ops.add_predicate(args.store, args.name, args.axis, args.description or "")
        print(f"Registered predicate '{entry.name}'")
        return 0

    def list(self, args: Any) -> int:
        sp = open_store(args.store, mode="readonly").store_path
        entries = [e.model_dump() for e in ops.list_predicates(args.store)]
        if self._fmt({"store": str(sp), "predicates": entries}, args.format): return 0
        if not entries:
            print(f"No predicates registered in {sp}")
            return 0
        print(f"Predicates in {sp}:")
        for e in entries: print(f"- {e['name']} | {e['axis']} | {e['description']}")
        return 0

    def show(self, args: Any) -> int:
        entry = ops.predicate(args.store, args.name)
        if self._fmt(entry.model_dump(), args.format): return 0
        print(f"{entry.name} | {entry.axis} | {entry.description}")
        return 0

    def validate(self, args: Any) -> int:
        errs = ops.check_predicates(args.store, args.name)
        if self._fmt({"valid": not errs, "errors": errs}, args.format): return 0 if not errs else 1
        print("PASS: predicates valid" if not errs else "FAIL: predicates invalid")
        for err in errs: print(f"- {err}")
        return 0 if not errs else 1

    def remove(self, args: Any) -> int:
        ops.remove_predicate(args.store, args.name)
        print(f"Removed predicate '{args.name}'")
        return 0

    def export(self, args: Any) -> int:
        text = yaml.safe_dump(ops.export_predicates(args.store), sort_keys=False, allow_unicode=True)
        if args.file == "-": print(text, end="")
        else: Path(args.file).write_text(text, "utf-8"); print(f"Exported predicates to {args.file}")
        return 0

    def sync(self, args: Any) -> int:
        mapping = yaml.safe_load(sys.stdin if args.file == "-" else Path(args.file).read_text("utf-8")) or {}
        report = ops.sync_predicates(args.store, mapping, args.prune)
        print("; ".join(f"{k}: {', '.join(v) or '-'}" for k, v in report.items()))
        return 0
