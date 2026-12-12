"""The CLI extension point: a consumer registers its own verbs on `sldb`.

The CLI counterpart of `sldb mcp --extension` (`sldb.mcp.extension`): where MCP
extensions register tools on a server, a CLI extension registers top-level
verbs (`sldb <verb> ...`) on the command line. An extension is a callable
`register(verbs)` that adds verbs to a `VerbRegistry`:

```python
def register(verbs):
    def saludar(args):
        print(f"hola {args.nombre}")
        return 0

    verbs.add("saludar", saludar, help="Saluda a alguien.",
              configure=lambda p: p.add_argument("--nombre", required=True))
```

and the operator loads it with the global, repeatable flag, taken off the
arguments before parsing (like the global `--actor`):

    sldb --extension my_package.cli:register saludar --nombre Ana

`handler(args)` receives the parsed namespace (with `args.command` set) and
returns the exit code, exactly like a built-in handler. `configure(parser)`
receives the verb's own `ArgumentParser` and declares its arguments, so
`sldb --extension ...:register saludar --help` and the top-level `--help`
list the verb with its help. A verb name that a built-in command already
owns, or that two extensions claim, is refused before anything runs.

The registry is built once per run and feeds both the parser
(`build_parser(extensions=...)`) and the dispatcher's handlers, so an
extension's `register` runs exactly once.
"""

from __future__ import annotations

import argparse
import importlib
from typing import Any, Callable, Iterable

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


def load_extension(spec: str) -> Extension:
    """The function named by `module:function`."""
    module, _, function = spec.partition(":")
    if not module or not function:
        raise ValueError(f"an extension is written module:function, not {spec!r}")
    found = getattr(importlib.import_module(module), function, None)
    if not callable(found):
        raise ValueError(f"{spec!r}: {module} has no callable {function!r}")
    return found


def build_registry(extensions: Iterable[ExtensionRef]) -> VerbRegistry:
    """Run every extension once over a fresh registry and return it."""
    registry = VerbRegistry()
    for ref in extensions:
        register = load_extension(ref) if isinstance(ref, str) else ref
        if not callable(register):
            raise ValueError(f"an extension is a module:function spec or a callable, not {ref!r}")
        register(registry)
    return registry


def coerce_registry(extensions: Iterable[ExtensionRef] | VerbRegistry) -> VerbRegistry:
    """A registry as given, or one built from specs/callables."""
    return extensions if isinstance(extensions, VerbRegistry) else build_registry(extensions)


def take_extensions(argv: list[str]) -> tuple[list[str], list[str]]:
    """The leading `--extension SPEC` values and the remaining arguments.

    The flag is global and leading, like `--actor`: it is taken off before
    parsing because the extension's verbs must exist in the parser before
    the verb itself is parsed. `--extension=SPEC` is accepted too.
    """
    specs: list[str] = []
    i = 0
    while i < len(argv):
        token = argv[i]
        if token == "--extension":
            if i + 1 >= len(argv):
                raise ValueError("--extension needs a MODULE:FUNCTION value")
            specs.append(argv[i + 1])
            i += 2
        elif token.startswith("--extension="):
            value = token.partition("=")[2]
            if not value:
                raise ValueError("--extension needs a MODULE:FUNCTION value")
            specs.append(value)
            i += 1
        else:
            break
    return specs, argv[i:]
