"""The built-in CLI handlers, registered by command family.

Each family imports its command modules lazily, when the CLI is built, so importing the
dispatcher alone does not load every command.
"""

from __future__ import annotations


def builtin_handlers() -> dict:
    """Every built-in verb's handler, `{command: handler}`."""
    handlers: dict = {}
    _load_1(handlers)
    _load_2(handlers)
    _load_3(handlers)
    _load_edges(handlers)
    return handlers


def _load_1(handlers: dict):
    from sldb.cli.commands.basic import BasicCLI
    from sldb.cli.commands.init import InitCLI
    from sldb.cli.commands.move import MoveCLI
    from sldb.cli.commands.help import HelpCLI
    from sldb.cli.commands.faq import FAQCLI
    from sldb.cli.commands.explore import ExploreCLI
    handlers.update({"extract": BasicCLI().extract, "render": BasicCLI().render, "validate": BasicCLI().validate})
    handlers.update({"init": InitCLI().init, "example": InitCLI().example, "move": MoveCLI().run, "help": HelpCLI().run, "faq": FAQCLI().run, "explore": ExploreCLI().run})


def _load_2(handlers: dict):
    from sldb.cli.commands.ast import ASTCLI
    from sldb.cli.commands.find import FindCLI
    from sldb.cli.commands.stores import StoresCLI
    from sldb.cli.commands.models import ModelsCLI
    from sldb.cli.commands.docs import DocsCLI
    handlers.update({"ast": ASTCLI().run, "find": FindCLI().run, "stores": StoresCLI().run})
    handlers.update({"models": ModelsCLI().run, "docs": DocsCLI().run})


def _load_3(handlers: dict):
    from sldb.cli.commands.selfdoc import SelfdocCLI
    from sldb.cli.commands.fields import FieldsCLI
    from sldb.cli.commands.sections import SectionsCLI
    from sldb.cli.commands.serve import ServeCLI
    from sldb.cli.commands.lint import lint_cli
    from sldb.cli.commands.semantic import SemanticCLI
    handlers.update({"fields": FieldsCLI().run, "sections": SectionsCLI().run, "semantic": SemanticCLI().run})
    handlers.update({"serve": ServeCLI().run, "lint": lint_cli})
    handlers["selfdoc"] = SelfdocCLI().run


def _load_edges(handlers: dict):
    from sldb.cli.commands.anchors import AnchorsCLI
    from sldb.cli.commands.edges import EdgesCLI
    from sldb.cli.commands.graph import GraphCLI
    from sldb.cli.commands.notations import NotationsCLI
    from sldb.cli.commands import mcp, rules, tags, views
    from sldb.cli.commands.primitives_mcp import PrimitivesMcpCLI
    from sldb.cli.commands.plugins import PluginsCLI

    handlers.update({"edges": EdgesCLI().run, "mcp": mcp.McpCLI().run, "primitives-mcp": PrimitivesMcpCLI().run, "anchors": AnchorsCLI().run, "graph": GraphCLI().run, "notations": NotationsCLI().run, "rules": rules.RulesCLI().run, "tags": tags.TagsCLI().run, "views": views.ViewsCLI().run, "plugins": PluginsCLI().run})

