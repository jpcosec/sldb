from __future__ import annotations
from sldb.cli.output_format import emit

from pathlib import Path
from typing import Any
import yaml

from sldb.api.stores.store_context import get_store_context
from sldb.api.documents.create_document import create_document
from sldb.api.documents.track_document_file import track_document_file
from sldb.api.documents.payload_save import save_document_payload
from sldb.api.documents.delete_document import delete_document
from sldb.api.documents.untrack_document import untrack_document
from sldb.api.documents.document_lookup import find_doc
from sldb.api.documents.document_payload import runtime_document
from sldb.cli.commands.docs_batch import track_glob
from sldb.store.io import load_store_index
from sldb.core.exceptions import SLDBASTError, SLDBError

class DocCLI:

    def run(self, args: Any) -> int:
        cmd_map = {"add": self.add, "track": self.track, "update": self.update, "untrack": self.untrack, "delete": self.delete}
        if args.doc_command not in cmd_map: raise SLDBError(f"Unknown doc command: {args.doc_command}")
        return cmd_map[args.doc_command](args)

    def _parse_payload(self, payload_arg: str) -> dict[str, Any]:
        p = Path(payload_arg)
        try:
            if p.exists(): return yaml.safe_load(p.read_text(encoding="utf-8"))
        except OSError: pass
        try:
            if not isinstance(data := yaml.safe_load(payload_arg), dict): raise SLDBASTError("Payload must be object.")
            return data
        except yaml.YAMLError as e: raise SLDBASTError(f"Parse error: {e}")

    def add(self, args: Any) -> int:
        created = create_document(args.store, args.model, str(Path(args.output).resolve()), self._parse_payload(args.payload), args.name, args.pythonpath)
        print(f"Created and tracked '{created.name}'")
        return 0

    def track(self, args: Any) -> int:
        if getattr(args, "glob", None) and getattr(args, "canonical", False): raise SLDBError("docs track --canonical cannot be combined with --glob.")
        if getattr(args, "glob", None): return track_glob(args)
        if not args.path: raise SLDBError("docs track needs a path or --glob.")
        tracked = track_document_file(args.store, args.model, args.path, args.name, args.pythonpath, args.force, reindex=getattr(args, "reindex", False), canonical=getattr(args, "canonical", False))
        print(f"Tracked '{tracked.name}'")
        if getattr(args, "canonical", False): print(tracked.canonical_diff or "already canonical")
        return 0

    def update(self, args: Any) -> int:
        sp, root = get_store_context(args.store)
        try:
            m_entry, _m_idx, doc = find_doc(sp, root, load_store_index(sp), args.doc)
        except SLDBError:
            page = next((c for c in (Path(args.doc), root / args.doc, root / f"{args.doc}.md") if c.is_file()), None)
            if page is None:
                raise
            shown = page.relative_to(root).as_posix() if page.is_relative_to(root) else str(page)
            raise SLDBError(
                f"Doc '{args.doc}' not found: '{shown}' exists on disk but is not tracked; "
                f"register it first with 'sldb docs track {shown} --model <Model>', then update."
            ) from None
        payload = self._merged_payload(args, sp, m_entry, doc, self._parse_payload(args.payload))
        save_document_payload(sp, m_entry.name, doc.name, payload, args.pythonpath)
        emit({"updated": doc.name, "model": m_entry.name, "path": doc.path}, getattr(args, "format", "text"), f"Updated '{doc.name}'")
        return 0

    def _merged_payload(self, args: Any, sp: Any, m_entry: Any, doc: Any, payload: dict[str, Any]) -> dict[str, Any]:
        """With `--merge`, first level only: the given keys replace theirs whole; the rest of the
        current payload is kept, then saved with the usual validation and rules."""
        if not getattr(args, "merge", False):
            return payload
        current = runtime_document(sp, args.pythonpath, f"{m_entry.name}/{doc.name}").payload
        return {**current, **payload}

    def untrack(self, args: Any) -> int:
        untracked = untrack_document(args.store, args.doc, args.pythonpath)
        print(f"Untracked '{untracked.name}'")
        return 0

    def delete(self, args: Any) -> int:
        """Untrack a document and delete its Markdown file, asking first unless --yes."""
        if not getattr(args, "yes", False) and not self._confirm(args.doc):
            print("Aborted.")
            return 1
        deleted = delete_document(args.store, args.doc, args.pythonpath)
        print(f"Deleted '{deleted.name}' ({deleted.model}) and its file {deleted.path}")
        return 0

    def _confirm(self, doc: str) -> bool:
        """Ask before deleting a file; a non-interactive stdin answers no."""
        try:
            return input(f"Delete '{doc}' and its Markdown file? [y/N] ").strip().lower() in {"y", "yes"}
        except EOFError:
            return False
