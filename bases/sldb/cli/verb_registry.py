"""The verbs a CLI extension registers: one handler, one parser, per name."""

from __future__ import annotations

import argparse
from typing import Any, Callable

#: `handler(args) -> exit_code`: what a verb runs with, the parsed namespace.
VerbHandler = Callable[[Any], int]

#: `configure(parser)`: declares a verb's own arguments on its parser.
VerbConfigure = Callable[[argparse.ArgumentParser], None]

#: `extension(verbs)`: registers an extension's verbs on the registry.
Extension = Callable[["VerbRegistry"], None]

#: What `--extension` accepts and `build_parser(extensions=...)` resolves:
#: a `MODULE:FUNCTION` spec, or the callable itself.
ExtensionRef = str | Extension


class VerbRegistry:
    """The verbs an extension registers: one handler, one parser, per name."""

    def __init__(self) -> None:
        self._verbs: dict[str, tuple[VerbHandler, str | None, VerbConfigure | None]] = {}

    def add(
        self,
        name: str,
        handler: VerbHandler,
        *,
        help: str | None = None,
        configure: VerbConfigure | None = None,
    ) -> None:
        """Register `handler` as `sldb <name>`; `configure` declares its arguments."""
        if not isinstance(name, str) or not name or name.startswith("-") or any(c.isspace() for c in name):
            raise ValueError(f"a verb name is a single word not starting with '-', not {name!r}")
        if not callable(handler):
            raise ValueError(f"verb {name!r}: the handler is not callable")
        if configure is not None and not callable(configure):
            raise ValueError(f"verb {name!r}: the configure function is not callable")
        if name in self._verbs:
            raise ValueError(f"verb {name!r} is registered twice")
        self._verbs[name] = (handler, help, configure)

    @property
    def handlers(self) -> dict[str, VerbHandler]:
        """`{verb: handler}` for the dispatcher."""
        return {name: handler for name, (handler, _, _) in self._verbs.items()}

    def names(self) -> list[str]:
        return list(self._verbs)

    def __bool__(self) -> bool:
        return bool(self._verbs)

    def apply(self, subparsers: argparse._SubParsersAction) -> None:
        """Add every registered verb to `subparsers`, the parser of the root command."""
        for name, (_, help_text, configure) in self._verbs.items():
            try:
                parser = subparsers.add_parser(name, help=help_text)
            except argparse.ArgumentError as error:
                raise ValueError(f"verb {name!r} is already a command of sldb") from error
            if configure is not None:
                configure(parser)
