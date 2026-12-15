from __future__ import annotations

import sys
from typing import Any

from sldb.stores.schema.model_registry.add_model import add_model
from sldb.stores.schema.model_registry.reindex_model import reindex_model
from sldb.stores.store_context import get_store_context
from sldb.stores.schema.model_registry.model_reference import resolve_model_ref
from sldb.store.io import load_store_index
from sldb.store.layout import store_exists
from sldb.core.exceptions import SLDBModelError, SLDBError


class ModelCLI:
    """Handles model contract registration and indexing."""

    def run(self, args: Any) -> int:
        """Dispatch model subcommands."""
        cmd_map = {
            "add": self.add,
            "update": self.update,
        }
        handler = cmd_map.get(args.model_command)
        if not handler:
            raise SLDBError(f"Unknown model command: {args.model_command}")
        return handler(args)

    def add(self, args: Any) -> int:
        sp, err = self._store_or_error(args)
        if err:
            return err
        idx = load_store_index(sp)
        model_type = self._resolve_or_report(args.model, args.pythonpath, idx)
        if model_type is None:
            return 1
        return self._register_or_noop(args, sp, idx, model_type)

    @staticmethod
    def _store_or_error(args: Any) -> tuple[Any, int]:
        sp = get_store_context(args.store)[0]
        if store_exists(sp):
            return sp, 0
        print(f"Store not found at {sp}. Run 'sldb stores init --path .' to create one, or pass --store with an existing store path.", file=sys.stderr)
        return sp, 2

    @staticmethod
    def _resolve_or_report(model_ref: str, pythonpath: str | None, idx: Any) -> type | None:
        try:
            return resolve_model_ref(model_ref, pythonpath)
        except SLDBModelError:
            ModelCLI._report_not_found(model_ref, idx)
            return None

    @staticmethod
    def _register_or_noop(args: Any, sp: Any, idx: Any, model_type: type) -> int:
        if any(m.name == model_type.__name__ for m in idx.models):
            print(f"Model '{model_type.__name__}' already registered.")
            return 0
        registration = add_model(sp, args.model, args.pythonpath, getattr(args, "canonical", False))
        print(f"Registered '{registration.name}'")
        return 0

    @staticmethod
    def _report_not_found(model_ref: str, idx: Any) -> None:
        names = sorted(m.name for m in idx.models)
        listed = ", ".join(names) if names else "none"
        print(f"Model '{model_ref.split(':', 1)[-1]}' not found. Available models: {listed}", file=sys.stderr)

    def update(self, args: Any) -> int:
        reindex_model(args.store, args.model, args.pythonpath, bump_version=getattr(args, "bump_version", False))
        print(f"Updated '{args.model}'")
        return 0
