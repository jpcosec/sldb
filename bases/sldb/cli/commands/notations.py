"""`sldb notations` command handler: list, sync, view, and resolve notations/views; from-graph."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from sldb.api import (
    evaluate_projection_view,
    list_projection_views,
    resolve_documents,
    resolve_view,
    sync_notation,
    sync_palette,
)
from sldb.views.notations.notation_listing import list_notations
from sldb.api.stores.open_store import open_store
from sldb.cli.commands.notations_from_graph import from_graph
from sldb.cli.commands.notations_spec_sync import is_spec_sync, spec_sync
from sldb.cli.commands.notations_validate import validate


def _store_of(args: Any) -> Path:
    """The `.sldb` directory `--store` names, or the one discovered from the working directory."""
    return open_store(args.store or None, mode="readonly").store_path


class NotationsCLI:
    """CLI surface for visual notations, palettes, views and diagram resolver."""

    def run(self, args: Any) -> int:
        """Dispatch to the handler of `args.notations_command`."""
        handler = {"list": self._list, "sync": self._sync, "validate": validate, "view": self._view, "resolve": self._resolve, "from-graph": from_graph}
        return handler[args.notations_command](args)

    def _dump(self, payload: Any) -> int:
        """Print the payload as JSON; returns the exit code."""
        print(json.dumps(payload, indent=2, ensure_ascii=False))
        return 0

    def _list(self, args: Any) -> int:
        store_path = _store_of(args)
        if args.views:
            return self._dump(list_projection_views(store_path, args.pythonpath))
        return self._dump(list_notations(store_path, args.pythonpath))

    def _sync(self, args: Any) -> int:
        """Specs or a catalog (`--spec`/`--catalog`), else a notation and/or a palette."""
        return spec_sync(args) if is_spec_sync(args) else self._sync_notation(args)

    def _sync_notation(self, args: Any) -> int:
        store_path = _store_of(args)
        if not args.notation and not args.palette:
            raise SystemExit("Specify --spec, --catalog, --notation <name|path> or --palette <name|path> to sync")
        reports = []
        if args.palette:
            reports.append(sync_palette(store_path, args.palette, pythonpath=args.pythonpath).to_dict())
        if args.notation:
            reports.append(sync_notation(store_path, args.notation, pythonpath=args.pythonpath).to_dict())
        return self._dump(reports[0] if len(reports) == 1 else {"reports": reports})

    def _view(self, args: Any) -> int:
        store_path = _store_of(args)
        resolver = evaluate_projection_view if args.projection else resolve_view
        return self._dump(resolver(store_path, args.spec, pythonpath=args.pythonpath))

    def _resolve(self, args: Any) -> int:
        store_path = _store_of(args)
        result = resolve_documents(store_path, args.notation, args.docs, relation_refs=args.relations, pythonpath=args.pythonpath)
        return self._dump(result)


__all__ = ["NotationsCLI"]
