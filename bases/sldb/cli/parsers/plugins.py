from __future__ import annotations
import argparse


def add_plugins_group(s: argparse._SubParsersAction) -> None:
    p = s.add_parser("plugins", help="Chequeos sobre la interfaz de un plugin.")
    sub = p.add_subparsers(dest="plugins_command", required=True)
    _lint(sub)


def _lint(s: argparse._SubParsersAction) -> None:
    lint = s.add_parser("lint", help="Lint a plugin interface by AST, without importing it: every public function needs a docstring and no generic sldb names.")
    lint.add_argument("module", help="Path to the interface file, its directory, or a dotted module name")
    lint.add_argument("--format", choices=("text", "json"), default="text")
