from __future__ import annotations

import difflib
import json
import sys
from pathlib import Path
from typing import Any

import yaml

from sldb.api.stores.store_context import get_store_context
from sldb.cli.commands.links_all import batch_requested, recover_all
from sldb.cli.utils import write_text
from sldb.links import project_document, recover_links, resolve_document_input


class LinkCLI:
    """Handles link recovery and document composition."""

    def recover(self, args: Any) -> int:
        if batch_requested(args): return recover_all(args)
        sp, root = get_store_context(args.store)
        res = recover_links(
            resolve_document_input(args.doc, sp), sp,
            include_transclusions=args.include_transclusions, depth=args.depth,
        )
        if args.links_only:
            return self._print_links_only(res)
        self._print_recovery(res, args.format)
        return 0 if not res.get("unresolved") else 1

    def _print_links_only(self, res: dict) -> int:
        targets = sorted(set(link["target"] for link in res.get("links", [])))
        for t in targets:
            print(t)
        return 0 if not res.get("unresolved") else 1

    def _print_recovery(self, res: dict, fmt: str) -> None:
        if fmt == "text":
            for link in res.get("links", []):
                self._print_link_text(link)
        elif fmt == "json":
            print(json.dumps(res, indent=2))
        else:
            print(yaml.dump(res, allow_unicode=True, sort_keys=False))

    def _print_link_text(self, link: dict) -> None:
        resolved = "ok" if link["resolved"] else "FAIL"
        if link.get("predicate"):
            w5h1 = f"[{link['w5h1_type']}]" if link.get("w5h1_type") else ""
            print(f"{link['kind']}: [{link['predicate']}]{w5h1} {link['target']} [{resolved}]")
        else:
            print(f"{link['kind']}: {link['target']} [{resolved}]")

    def compose(self, args: Any) -> int:
        section = getattr(args, "section", None)
        check = getattr(args, "check", False)
        gen_header = getattr(args, "generated_header", False)
        if check and (args.output == "-" or args.format != "markdown"):
            print("docs compose --check requires -o <file> with --format markdown", file=sys.stderr)
            return 2
        if gen_header and args.format != "markdown":
            print("docs compose --generated-header requires --format markdown", file=sys.stderr)
            return 2
        sp, root = get_store_context(args.store)
        doc = resolve_document_input(args.doc, sp)
        res = project_document(doc, sp, section=section, links_base=self._links_base(args, doc), generated_header=gen_header)
        if res.get("missing_section"):
            print(f"docs compose: no section {section!r} in {doc}", file=sys.stderr)
            return 1
        if args.format != "markdown":
            self._write_composed(args, res)
            return 0 if not res["unresolved"] else 1
        expected = res["markdown"] + "\n"
        if check:
            return self._check(args, expected, res)
        write_text(args.output, expected)
        return 0 if not res["unresolved"] else 1

    @staticmethod
    def _check(args: Any, expected: str, res: dict) -> int:
        out = Path(args.output)
        if res["unresolved"]:
            print(f"docs compose --check: unresolved transclusions: {', '.join(res['unresolved'])}", file=sys.stderr)
            return 1
        if not out.exists():
            print(f"docs compose --check: {out} does not exist; the projected document differs", file=sys.stderr)
            return 1
        actual = out.read_text(encoding="utf-8")
        if actual == expected:
            return 0
        print(f"docs compose --check: {out} differs from the composed document", file=sys.stderr)
        sys.stderr.writelines(difflib.unified_diff(actual.splitlines(keepends=True), expected.splitlines(keepends=True), fromfile=str(out), tofile="composed"))
        return 1

    @staticmethod
    def _links_base(args: Any, doc: Path) -> Path | None:
        if not getattr(args, "render_links", False): return None
        return doc.parent if args.output == "-" else Path(args.output).resolve().parent

    def _write_composed(self, args: Any, res: dict) -> None:
        if args.format == "markdown":
            write_text(args.output, res["markdown"] + "\n")
        elif args.format == "yaml":
            write_text(args.output, yaml.safe_dump(res, sort_keys=False, allow_unicode=True))
        else:
            write_text(args.output, json.dumps(res, indent=2))
