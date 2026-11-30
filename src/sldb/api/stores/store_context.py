"""The store and project root an argument names, as a pair: what the CLI and the consumers that
predate `open_store` ask for."""

from __future__ import annotations

from pathlib import Path

from sldb.api.stores.open_store import open_store


def get_store_context(store_arg: str | None, mode: str = "default") -> tuple[Path, Path]:
    """`(store path, project root)` of the store `store_arg` names (path, alias or None to
    discover it). It starts an operation as `open_store` does: once per command or session."""
    location = open_store(store_arg, mode)
    return location.store_path, location.project_root
