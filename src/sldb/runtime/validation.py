from __future__ import annotations
import json
from functools import lru_cache
from pathlib import Path
from typing import get_args, Any, Literal
from sldb.core.ast import AST_Handler
from sldb.ports.command_scope import memo
from sldb.core.renderer_engine.config import get_config
from sldb.core.data_extractor import DataExtractor
from sldb.core.renderer import SLDBRenderer
from sldb.core.template_extractor import TemplateExtractor
# The only re-export of this module: these two take a template, not a model class, so they moved
# to the render axis (core/template_payload.py); deskops imports them from here.
from sldb.core.template_payload import extract_payload, render_markdown  # noqa: F401
from sldb.models.structured_doc import StructuredNLDoc

class Validator:
    def __init__(self, model_type: type[StructuredNLDoc]):
        self.model_type, self.ast_handler, self.template_extractor, self.data_extractor, self.renderer = model_type, AST_Handler(), TemplateExtractor(), DataExtractor(), SLDBRenderer()

    def _get_recipes(self) -> list[dict[str, Any]]:
        return _recipes(self.model_type.__template__)

    def extract(self, markdown: str) -> dict[str, Any]:
        kept = memo("validator.extract")
        if kept is None:
            return self._extract(markdown)
        key = (self.model_type, get_config(), markdown)
        if key not in kept:
            kept[key] = json.dumps(self._extract(markdown))
        return json.loads(kept[key])

    def _extract(self, markdown: str) -> dict[str, Any]:
        values = self.data_extractor.extract_values(self.ast_handler.split_nodes(markdown), self._get_recipes(), raw_markdown=markdown)
        return self.model_type(**self._without_absent_defaults(values)).model_dump(mode="json", exclude_none=True)

    def extract_unvalidated(self, markdown: str) -> dict[str, Any]:
        """El payload tal como el documento lo trae, sin que el modelo lo juzgue: un documento hoy
        inválido (un campo requerido ausente, un valor que el modelo rechaza) igual se puede leer,
        para que una escritura que lo repara se juzgue por su resultado y no por su estado previo
        (`model_construct` no valida, pero el volcado sale con la misma forma que `extract`)."""
        values = self.data_extractor.extract_values(self.ast_handler.split_nodes(markdown), self._get_recipes(), raw_markdown=markdown)
        return self.model_type.model_construct(**self._without_absent_defaults(values)).model_dump(mode="json", exclude_none=True)

    def _without_absent_defaults(self, values: dict[str, Any]) -> dict[str, Any]:
        """A field the document does not carry comes out of extraction as None; if the model gives
        it a default, drop it so the default applies (a field added later does not invalidate the
        documents written before it)."""
        fields = self.model_type.model_fields
        values = {k: (None if self._is_null_literal(v, fields.get(k)) else v) for k, v in values.items()}
        return {k: v for k, v in values.items() if not (v is None and k in fields and not fields[k].is_required())}

    @staticmethod
    def _is_null_literal(value: Any, field: Any) -> bool:
        """The `null` a None `rev` renders as, read back as None when the field accepts None."""
        return isinstance(value, str) and value.strip() == "null" and field is not None and type(None) in get_args(field.annotation)

    def render(self, data: dict[str, Any], ref_root: Path | None = None) -> str:
        """The model's Markdown for `data`. Inside a command scope (`sldb.ports.command_scope`)
        the same payload of the same model is rendered once per command (a write renders its
        document to check it, then again to check its round trip); a render that reads other
        files (`ref_root`) is never kept."""
        kept = memo("validator.render") if ref_root is None else None
        if kept is None:
            return self.renderer.render(self.model_type(**data), ref_root)
        model = self.model_type(**data)
        key = (self.model_type, get_config(), model.model_dump_json())
        if key not in kept:
            kept[key] = self.renderer.render(model, ref_root)
        return kept[key]

    def _get_input_data(self, markdown: str | None, data: dict[str, Any] | None) -> dict[str, Any]:
        if markdown is not None: return self.extract(markdown)
        if data is not None: return self.model_type(**data).model_dump(mode="json", exclude_none=True)
        raise ValueError("Either markdown or data must be provided for validation.")

    def _get_data_fields(self) -> set[str]:
        """The fields that must roundtrip: `rev` always, `optrev` when present.

        `render`/`py` markers are display-only and stay out. The contract for
        `optrev` ("if present, it should still extract and render symmetrically")
        is what this set enforces: validate used to collect `rev` only, so an
        `optrev` field could lose its content and still report PASS.
        """
        recipes, fields = self._get_recipes(), set()
        for r in recipes:
            markers = r.get("props_info", []) + ([r["marker"]] if "marker" in r else [])
            markers.extend(item["marker"] for item in r.get("markers", []))
            markers.extend(cm["marker"] for cm in r.get("col_markers", {}).values())
            for m in markers:
                if getattr(m, "is_reversible", False) or getattr(m, "is_optional", False): fields.add(m.name)
                elif isinstance(m, dict) and m.get("kind") in ("rev", "optrev"): fields.add(m.get("name"))
        return fields

    def _check_render_validity(self, input_data: dict[str, Any], extracted: dict[str, Any]) -> bool:
        def _norm(val): return val.strip() if isinstance(val, str) else val
        return all(_norm(input_data.get(f)) == _norm(extracted.get(f)) for f in self._get_data_fields())

    def validate(self, markdown: str | None = None, data: dict[str, Any] | None = None, mode: Literal["render_validity", "strict_roundtrip"] = "render_validity") -> tuple[bool, dict[str, Any]]:
        input_data = self._get_input_data(markdown, data)
        rendered = self.render(input_data)
        extracted = self.extract(rendered)
        is_valid = input_data == extracted if mode == "strict_roundtrip" else self._check_render_validity(input_data, extracted)
        details = {"mode": "input" if markdown is not None else "data", "validation_mode": mode, "model": f"{self.model_type.__module__}:{self.model_type.__name__}", "input_data": input_data, "rendered_markdown": rendered, "extracted_payload": extracted}
        return is_valid, details

@lru_cache(maxsize=512)
def _recipes(template: str) -> list[dict[str, Any]]:
    """A template's extraction recipes: the template is stable per model, so it is split once
    (it used to be re-parsed on every extract and every validate)."""
    return TemplateExtractor().extract_nodes(AST_Handler().split_nodes(template))

def extract_model_data(m: type[StructuredNLDoc], md: str) -> dict[str, Any]: return Validator(m).extract(md)
def extract_model_data_unvalidated(m: type[StructuredNLDoc], md: str) -> dict[str, Any]: return Validator(m).extract_unvalidated(md)
def validate_model_input_roundtrip(m: type[StructuredNLDoc], md: str) -> tuple[bool, dict[str, Any]]: return Validator(m).validate(markdown=md)
def validate_model_data_roundtrip(m: type[StructuredNLDoc], d: dict[str, Any]) -> tuple[bool, dict[str, Any]]: return Validator(m).validate(data=d)
def render_model_markdown(m: type[StructuredNLDoc], d: dict[str, Any], ref_root: Path | None = None) -> str: return Validator(m).render(d, ref_root)
