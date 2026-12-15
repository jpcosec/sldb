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

import importlib
from typing import Iterable

from sldb.cli.extension_args import take_extensions
from sldb.cli.verb_registry import Extension, ExtensionRef, VerbConfigure, VerbHandler, VerbRegistry

__all__ = ["Extension", "ExtensionRef", "VerbConfigure", "VerbHandler", "VerbRegistry", "build_registry", "coerce_registry", "load_extension", "take_extensions"]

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



