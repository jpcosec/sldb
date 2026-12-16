from __future__ import annotations

from typing import Any

from sldb.cli.commands.plugins_lint import plugins_lint_command


class PluginsCLI:
    """`sldb plugins …`: comandos sobre plugins de sldb."""

    def run(self, args: Any) -> int:
        if args.plugins_command == "lint":
            return plugins_lint_command(args)
        return 2
