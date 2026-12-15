from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any
import yaml

from sldb.core.exceptions import SLDBModelDraftError, SLDBModelEditError, SLDBModelError, SLDBValidationError
from sldb.runtime.validation import validate_model_input_roundtrip
from sldb.cli.commands.models_utils import registered_model_source, tracked_docs_for_model
from sldb.stores.schema.model_drafts.source_location import draft_path as get_draft_path
from sldb.stores.schema.model_drafts.draft_loading import load_model_from_path
from sldb.stores.schema.model_drafts.draft_validation import promote_model_draft
from sldb.stores.schema.model_drafts.draft_contract import validate_template_contract

class ModelsValidateCLI:
    def validate(self, args: Any) -> int:
        path, mod, attr = registered_model_source(args)
        d_path = get_draft_path(path)
        m_path = d_path if d_path.exists() else path
        m_type = load_model_from_path(m_path, mod, attr, args.pythonpath)
        details = self._init_validate_details(args.model, d_path, m_path)
        self._run_validations(args, m_type, details)
        self._handle_promotion(args, path, d_path, details)
        return self._output_validate(args, details)

    def _init_validate_details(self, model: str, d_path: Path, m_path: Path) -> dict[str, Any]:
        return {"model": model, "draft": d_path.exists(), "path": str(m_path), "documents": []}

    def _run_validations(self, args: Any, m_type: Any, details: dict[str, Any]) -> None:
        try:
            validate_template_contract(m_type)
            for d_name, d_path in tracked_docs_for_model(args):
                self._validate_doc(args.model, d_name, d_path, m_type, details)
        except (SLDBValidationError, SLDBModelError):
            raise
        except Exception as exc:
            raise SLDBModelEditError(f"Draft for '{args.model}' is invalid: {exc}") from exc

    def _validate_doc(self, model: str, d_name: str, d_path: str, m_type: Any, details: dict[str, Any]) -> None:
        valid, d_details = validate_model_input_roundtrip(m_type, Path(d_path).read_text(encoding="utf-8"))
        details["documents"].append({"name": d_name, "path": d_path, "valid": valid})
        if not valid:
            raise SLDBValidationError(f"Draft for '{model}' failed validation on '{d_name}'.", d_details)

    def _handle_promotion(self, args: Any, path: Path, d_path: Path, details: dict[str, Any]) -> None:
        if args.promote:
            self._promote_draft(args, path, d_path, details)
        else:
            details["promoted"] = False

    def _promote_draft(self, args: Any, path: Path, draft_path: Path, details: dict[str, Any]) -> None:
        """`sldb.api.promote_model_draft`: install the draft and reindex, putting the active model,
        the draft and the indexes back if the reindex fails."""
        if not draft_path.exists():
            raise SLDBModelDraftError(f"No draft template for '{args.model}' to promote.")
        backfill = getattr(args, "backfill", False)
        report = promote_model_draft(args.store, args.model, args.pythonpath, backfill=backfill)
        if not backfill:  # the reindex line `models update` prints; json/yaml keep stdout parseable
            print(f"Updated '{args.model}'", file=sys.stdout if args.format == "text" else sys.stderr)
        details["promoted"] = True
        if backfill:
            details.update({"version": report.version, "backfill": report.backfill})

    def _output_validate(self, args: Any, details: dict[str, Any]) -> int:
        if args.format == "text":
            return self._output_validate_text(args, details)
        res = {"valid": True, **details}
        if args.format == "json":
            print(json.dumps(res, indent=2))
        else:
            print(yaml.safe_dump(res, sort_keys=False, allow_unicode=True))
        return 0

    def _output_validate_text(self, args: Any, details: dict[str, Any]) -> int:
        docs = details["documents"]
        status = "PASS" if not docs or all(d["valid"] for d in docs) else "FAIL"
        d_label = "draft" if details["draft"] else "active model"
        print(f"{status}: validated {d_label} for '{args.model}'")
        return 0

