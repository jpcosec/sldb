"""Parsers of the `stores` commands that read or write the `.sldb/store.yaml` declaration."""
from __future__ import annotations


def add_declaration_parsers(s) -> None:
    _declare(s); _build(s); _scaffold(s); _prune_missing(s); _install_package(s)


def _install_package(s):
    b = s.add_parser("install-package", help="Install a consumer package's declaration (models including RuleDoc when it seeds rules, predicates, includes, tags, notations, seeds) into the store; without --apply, report what would change.")
    b.add_argument("package", help="Installed `sldb.plugins` package name, a module:function spec, or a YAML/JSON declaration file")
    b.add_argument("--store", help="Store path (its project root or .sldb directory); created when absent and --apply")
    b.add_argument("--apply", action="store_true", help="Write the install (default: report only)")
    b.add_argument("--format", choices=("text", "json", "yaml"), default="text")

def _declare(s):
    d = s.add_parser("declare", help="Print the store.yaml declaration the current index implies.")
    d.add_argument("--store", help="Store path")
    d.add_argument("--write", action="store_true", help="Write it to .sldb/store.yaml")

def _build(s):
    b = s.add_parser("build", help="Rebuild the store from .sldb/store.yaml, the tracked Markdown and the models.")
    b.add_argument("--store", help="Store path")
    b.add_argument("--check", action="store_true", help="Rebuild a scratch copy of the sources and compare, writing nothing here")
    b.add_argument("--keep", metavar="DIR", help="With --check: build the copy in DIR (new or empty) and leave it there, pass or fail, for a later step to read (sldb selfdoc check) without a second build")
    b.add_argument("--pythonpath", help="Project path")
    b.add_argument("--format", choices=("text", "json", "yaml"), default="text")

def _prune_missing(s):
    b = s.add_parser("prune-missing", help="Take the include.paths entries of .sldb/store.yaml whose file is gone out of the declaration; without --apply, report what would go.")
    b.add_argument("--store", help="Store path")
    b.add_argument("--apply", action="store_true", help="Write the declaration without them (default: report only)")
    b.add_argument("--format", choices=("text", "json", "yaml"), default="text")

def _scaffold(s):
    b = s.add_parser("scaffold", help="Create the folders and seed files .sldb/store.yaml declares; without --apply, report what is pending.")
    b.add_argument("--store", help="Store path")
    b.add_argument("--apply", action="store_true", help="Write them (default: report only)")
    b.add_argument("--format", choices=("text", "json", "yaml"), default="text")
