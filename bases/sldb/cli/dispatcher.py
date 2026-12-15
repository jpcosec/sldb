from __future__ import annotations
import sys
from typing import Any
from sldb.cli.dispatcher_handlers import builtin_handlers
from sldb.cli.parser import build_parser
from sldb.cli.commands.help_texts import SHORT_ARGPARSE_HELP
from sldb.cli.subcommand_errors import parse_reporting_subcommand

class CLI:
    def __init__(self):
        self.handlers = builtin_handlers()

    def run(self, argv: Any = None) -> int:
        """With an extension the one-screen help would hide its verbs, so `-h`/`--help` goes
        through the parser, which lists them."""
        tokens = list(sys.argv[1:] if argv is None else argv)
        try:
            specs, tokens, registry, handlers = self._load_extensions(tokens)
        except (ValueError, ImportError) as e:
            print(f"sldb --extension: {e}", file=sys.stderr); return 2
        if not specs and self._check_help(tokens): return 0
        args = self._parse_or_report(tokens, registry)
        if isinstance(args, int): return args
        return self._dispatch(args, handlers)

    def _load_extensions(self, tokens: Any) -> tuple[Any, Any, Any, dict]:
        from sldb.cli.extension import build_registry, take_extensions
        specs, tokens = take_extensions(tokens)
        registry = build_registry(specs) if specs else None
        return specs, tokens, registry, self._handlers_with(registry)

    def _parse_or_report(self, tokens: Any, registry: Any) -> Any:
        try:
            return self._parse_args(tokens, registry)
        except ValueError as e:
            print(f"sldb --extension: {e}", file=sys.stderr); return 2

    def _handlers_with(self, registry: Any) -> dict:
        """The built-in handlers plus the extension's, refusing a shadowed name."""
        if not registry: return self.handlers
        handlers = dict(self.handlers)
        for name, handler in registry.handlers.items():
            if name in handlers: raise ValueError(f"verb {name!r} is already a command of sldb")
            handlers[name] = handler
        return handlers

    def _check_help(self, argv: Any) -> bool:
        if argv in (["-h"], ["--help"]): print(SHORT_ARGPARSE_HELP); return True
        return False

    def _parse_args(self, argv: Any, extensions: Any = None) -> Any:
        from sldb.cli.commands.docs_create_flags import expand_docs_create_flags
        expanded = expand_docs_create_flags(argv)
        if isinstance(expanded, int): return expanded
        parser = build_parser(extensions=extensions)
        try: return parse_reporting_subcommand(parser, expanded if expanded is not None else argv)
        except SystemExit as e: return e.code if isinstance(e.code, int) else (0 if e.code is None else 1)

    def _dispatch(self, args: Any, handlers: Any = None) -> int:
        handler = (self.handlers if handlers is None else handlers).get(args.command)
        if not handler: print(f"Unknown command: {args.command}"); return 2
        return handler(args)
