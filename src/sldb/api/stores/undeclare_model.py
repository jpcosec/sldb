"""Dropping a model from a store's `store.yaml` (`undeclare_model`) while leaving every other
byte of the file as authored: only the entry's own lines go, located through the YAML node
marks."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from sldb.api.stores.store_declaration import declaration_path, load_declaration, save_declaration
from sldb.api.stores.yaml_entry_spans import model_entry_spans


def undeclare_model(store_path: Path, model_name: str) -> bool:
    """Drop `model_name` from the declaration's `models`, leaving the rest of the file untouched.

    Only the entry's own lines go (located through the YAML node marks, so key order, quoting
    and flow entries inside a block list do not matter); every other byte -- comments, blank
    lines, the formatting of the remaining entries -- stays as authored. A flow-style `models`
    list, which `save_declaration` never writes, has no lines of its own to spare, so it falls
    back to filtering the model and saving the declaration. Returns False when the store has
    no declaration or the model was not declared in it.
    """
    path = declaration_path(store_path)
    text = path.read_text(encoding="utf-8") if path.is_file() else ""
    found = _models_section(text, model_name) if text else None
    if found is None:
        return False
    document, position, models, matches = found
    if models.flow_style:
        return _undeclare_by_saving(store_path, model_name)
    path.write_text(_without_entries(text, document, position, models, matches), encoding="utf-8")
    return True


def _models_section(text: str, model_name: str) -> tuple[Any, int, Any, list] | None:
    """`(document, position of models, models node, matching entries)`, or None when the
    declaration has no block `models` list declaring `model_name`."""
    document = yaml.compose(text, Loader=getattr(yaml, "CSafeLoader", yaml.SafeLoader))
    position, models = _models_node(document)
    if not isinstance(models, yaml.SequenceNode):
        return None
    matches = [item for item in models.value if isinstance(item, yaml.MappingNode) and _declared_model_name(item) == model_name]
    return (document, position, models, matches) if matches else None


def _models_node(document: Any) -> tuple[int | None, Any]:
    """`(position, node)` of the top-level `models` key; `(None, None)` without one."""
    if not isinstance(document, yaml.MappingNode):
        return None, None
    return next(
        ((i, value) for i, (key, value) in enumerate(document.value) if isinstance(key, yaml.ScalarNode) and key.value == "models"),
        (None, None),
    )


def _undeclare_by_saving(store_path: Path, model_name: str) -> bool:
    """A flow-style `models` list has no lines of its own: filter the model and save."""
    declaration = load_declaration(store_path)
    declaration.models = [m for m in declaration.models if m.get("name") != model_name]
    save_declaration(store_path, declaration)
    return True


def _without_entries(text: str, document: Any, position: int, models: Any, matches: list) -> str:
    """`text` without the lines of the matched entries; every other byte as authored."""
    lines = text.splitlines(keepends=True)
    section_end = document.value[position + 1][0].start_mark.line if position + 1 < len(document.value) else len(lines)
    spans = model_entry_spans(lines, models.value, matches, section_end)
    return "".join(line for i, line in enumerate(lines) if not any(start <= i < end for start, end in spans))


def _declared_model_name(item: yaml.MappingNode) -> str | None:
    return next((value.value for key, value in item.value
                 if isinstance(key, yaml.ScalarNode) and key.value == "name" and isinstance(value, yaml.ScalarNode)), None)


