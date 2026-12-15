"""Model source helpers for the `models` commands."""
from __future__ import annotations

from pathlib import Path
from typing import Any

from sldb.stores.schema.model_drafts.source_location import locate_model_source
from sldb.stores.store_context import get_store_context

def registered_model_source(args: Any) -> tuple[Path, str, str]:
    source = locate_model_source(args.store, args.model, getattr(args, "pythonpath", None))
    return source.path, source.module_name, source.attr_path

def tracked_docs_for_model(args: Any) -> list[tuple[str, str]]:
    from sldb.store.facade import get_tracked_docs
    sp, root = get_store_context(args.store)
    return get_tracked_docs(args.model, sp, root)
