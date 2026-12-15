"""The loader behind `legacy_paths`: an old name becomes the current module itself."""

from __future__ import annotations

import importlib
import importlib.abc


class AliasLoader(importlib.abc.Loader):
    """Load an old module name as the module that now holds it (same object)."""

    def __init__(self, target: str) -> None:
        self.target = target

    def create_module(self, spec):  # noqa: ANN001 - importlib protocol
        return importlib.import_module(self.target)

    def exec_module(self, module) -> None:  # noqa: ANN001 - importlib protocol
        return None
