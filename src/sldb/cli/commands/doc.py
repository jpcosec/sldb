from __future__ import annotations
from sldb.api.stores.declaration_sync import forget_tracked
from sldb.cli.output_format import emit

from pathlib import Path
from typing import Any
import yaml

from sldb.cli.store_context import get_store_context
from sldb.api.documents.create_document import create_document
from sldb.api.documents.track_document_file import track_document_file
from sldb.api.rules.rule_writes import refuse_unknown_family
from sldb.api.documents.delete_document import delete_document
from sldb.api.documents.untrack_document import forget_document, untrack_document
from sldb.cli.model_utils import resolve_model_ref
from sldb.api.documents.document_lookup import find_doc
from sldb.cli.commands.docs_batch import track_glob
from sldb.runtime.validation import render_model_markdown, validate_model_input_roundtrip
from sldb.store.io import load_store_index, save_models_index, store_lock
from sldb.store.io.shards import save_document_shard
from sldb.store.layout import documents_shard_path
from sldb.store.derived_rebuild import rebuild_derived_indexes
from sldb.store.model_node import stamp_model_node
from sldb.store.ops import cascade_store_hash
from sldb.store import documents_hash
from sldb.core.exceptions import SLDBValidationError, SLDBASTError, SLDBError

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
        if getattr(args, "glob", None): return track_glob(args)
        if not args.path: raise SLDBError("docs track needs a path or --glob.")
        tracked = track_document_file(args.store, args.model, args.path, args.name, args.pythonpath, args.force, reindex=getattr(args, "reindex", False))
        print(f"Tracked '{tracked.name}'")
        return 0

    @staticmethod
    def _write_and_rehash(root: Any, doc: Any, model_type: Any, rendered: str) -> None:
        """Write the rendered Markdown and record both hashes plus the per-field map."""
        from sldb.api.documents.payload_save_steps import write_rendered_document
        write_rendered_document(root, doc, model_type, rendered, via="update_document")

    def update(self, args: Any) -> int:
        sp, root = get_store_context(args.store)
        m_entry, m_idx, doc = find_doc(sp, root, load_store_index(sp), args.doc)
        model_type = resolve_model_ref(m_entry.model_ref, args.pythonpath)
        rendered = render_model_markdown(model_type, self._parse_payload(args.payload), root)
        if not validate_model_input_roundtrip(model_type, rendered)[0]: raise SLDBValidationError("Update fail", validate_model_input_roundtrip(model_type, rendered)[1])
        refuse_unknown_family(sp, model_type, self._parse_payload(args.payload), args.pythonpath)
        self._write_and_rehash(root, doc, model_type, rendered)
        self._save_updated(sp, root, load_store_index(sp), m_entry, m_idx, doc, args, model_type)
        emit({"updated": doc.name, "model": m_entry.name, "path": doc.path}, getattr(args, "format", "text"), f"Updated '{doc.name}'")
        return 0

    def _save_updated(self, sp: Any, root: Path, idx: Any, m_entry: Any, m_idx: Any, doc: Any, args: Any, model_type: Any = None) -> None:
        with store_lock(sp):
            save_document_shard(documents_shard_path(sp, m_entry.name, doc.name), doc)
            documents_hash.note(sp, m_entry.name, doc)
            # PLAN 15 capa 8: the model node correct right away, not blanked for a later rebuild
            stamp_model_node(m_idx, documents_hash.roster_hash_of(sp, m_entry.name), model_type)
            m_idx.documents_count = documents_hash.count_of(sp, m_entry.name)
            save_models_index(root / m_entry.models_index, m_idx)
            rebuild_derived_indexes(sp, root, resolve_model_ref, args.pythonpath)  # semantic, sections, edges
            cascade_store_hash(sp, root, idx)

    def _save_untracked(self, sp: Any, root: Path, idx: Any, args: Any, m_entry: Any, m_idx: Any, doc: Any) -> None:
        forget_document(sp, root, idx, m_entry, m_idx, doc, args.pythonpath)
        forget_tracked(sp, doc.path)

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
