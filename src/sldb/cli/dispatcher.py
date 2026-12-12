from __future__ import annotations
import sys
from typing import Any
from sldb.cli.parser import build_parser
from sldb.cli.commands.help_texts import SHORT_ARGPARSE_HELP
from sldb.cli.subcommand_errors import parse_reporting_subcommand

class CLI:
    def __init__(self):
        self.handlers = {}
        self._load_1()
        self._load_2()
        self._load_3()
        self._load_edges()

    def _load_1(self):
        from sldb.cli.commands.basic import BasicCLI
        from sldb.cli.commands.init import InitCLI
        from sldb.cli.commands.move import MoveCLI
        from sldb.cli.commands.help import HelpCLI
        from sldb.cli.commands.faq import FAQCLI
        from sldb.cli.commands.explore import ExploreCLI
        self.handlers.update({"extract": BasicCLI().extract, "render": BasicCLI().render, "validate": BasicCLI().validate})
        self.handlers.update({"init": InitCLI().init, "example": InitCLI().example, "move": MoveCLI().run, "help": HelpCLI().run, "faq": FAQCLI().run, "explore": ExploreCLI().run})

    def _load_2(self):
        from sldb.cli.commands.ast import ASTCLI
        from sldb.cli.commands.find import FindCLI
        from sldb.cli.commands.stores import StoresCLI
        from sldb.cli.commands.models import ModelsCLI
        from sldb.cli.commands.predicates import PredicatesCLI
        from sldb.cli.commands.docs import DocsCLI
        self.handlers.update({"ast": ASTCLI().run, "find": FindCLI().run, "stores": StoresCLI().run})
        self.handlers.update({"models": ModelsCLI().run, "predicates": PredicatesCLI().run, "docs": DocsCLI().run})

    def _load_3(self):
        from sldb.cli.commands.selfdoc import SelfdocCLI
        from sldb.cli.commands.fields import FieldsCLI
        from sldb.cli.commands.sections import SectionsCLI
        from sldb.cli.commands.serve import ServeCLI
        from sldb.cli.commands.lint import lint_cli
        from sldb.cli.commands.semantic import SemanticCLI
        self.handlers.update({"fields": FieldsCLI().run, "sections": SectionsCLI().run, "semantic": SemanticCLI().run})
        self.handlers.update({"serve": ServeCLI().run, "lint": lint_cli})
        self.handlers["selfdoc"] = SelfdocCLI().run
        self._load_addresses()

    def _load_edges(self):
        from sldb.cli.commands.anchors import AnchorsCLI
        from sldb.cli.commands.edges import EdgesCLI
        from sldb.cli.commands.graph import GraphCLI
        from sldb.cli.commands.notations import NotationsCLI
        from sldb.cli.commands import mcp, rules, tags, views
        self.handlers.update({"edges": EdgesCLI().run, "mcp": mcp.McpCLI().run, "anchors": AnchorsCLI().run, "graph": GraphCLI().run, "notations": NotationsCLI().run, "rules": rules.RulesCLI().run, "tags": tags.TagsCLI().run, "views": views.ViewsCLI().run})

    def _load_addresses(self):
        """The raw address surface: `legacy ls|get|glob|find|recover|compose`.

        Addresses are `st.{Model}.doc.field` (structural), `se.tag` (semantic) and
        `gse.tag` (global semantic). The singular top-level aliases (`ls`, `get`,
        `glob`, `raw-find`, `recover`, `compose`) are the pre-redesign spelling and
        route to the same handler.
        """
        from sldb.cli.commands.legacy import LegacyCLI
        legacy = LegacyCLI()
        self.handlers["legacy"] = legacy.run
        for alias in ("ls", "get", "glob", "raw-find", "recover", "compose"):
            self.handlers[alias] = self._alias_to_legacy(legacy, "find" if alias == "raw-find" else alias)

    @staticmethod
    def _alias_to_legacy(legacy, name: str):
        def _run(args):
            args.legacy_command = name
            return legacy.run(args)
        return _run

    def run(self, argv: Any = None) -> int:
        from sldb.cli.extension import build_registry, take_extensions
        tokens = list(sys.argv[1:] if argv is None else argv)
        try:
            specs, tokens = take_extensions(tokens)
            registry = build_registry(specs) if specs else None
            handlers = self._handlers_with(registry)
        except (ValueError, ImportError) as e:
            print(f"sldb --extension: {e}", file=sys.stderr); return 2
        # With an extension the one-screen help would hide its verbs, so
        # `-h`/`--help` goes through the parser, which lists them.
        if not specs and self._check_help(tokens): return 0
        try:
            args = self._parse_args(tokens, registry)
        except ValueError as e:
            print(f"sldb --extension: {e}", file=sys.stderr); return 2
        if isinstance(args, int): return args
        return self._dispatch(args, handlers)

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
