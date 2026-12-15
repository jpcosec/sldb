"""Add or remove a field in a model's draft contract.

A field edit also edits the model's template: the field must have a marker in
`__template__` or it would never render nor extract — a phantom field.
"""

from __future__ import annotations

from pathlib import Path

from sldb.stores.documents.data_values import parse_data_value
from sldb.stores.schema.model_drafts.field_blocks import field_block, insert_field_block, remove_field_block
from sldb.stores.schema.model_drafts.model_draft import ModelDraft
from sldb.stores.schema.model_drafts.source_location import locate_model_source
from sldb.stores.schema.model_drafts.template_literals import (
    declares_template,
    insert_template_assignment,
    read_template_literal,
    replace_template_literal,
)
from sldb.stores.schema.model_drafts.template_sections import append_section, remove_field_section, section_for_field
from sldb.stores.schema.model_registry.load_registered_model import load_registered_model
from sldb.stores.open_store import open_store


def add_model_field(store: str | Path | None, model_name: str, field_name: str, field_type: str = "str", description: str = "", default: str | None = None, pythonpath: str | None = None) -> ModelDraft:
    """Declare a new field in the model's draft, plus its template section.

    Args:
        store: The store registering the model (path, alias, or None to discover it).
        model_name: Registered model name.
        field_name: Name of the new field.
        field_type: Python annotation of the field, as source text (e.g. `int`, `list[str]`).
        description: The field's description.
        default: Default value written as JSON or YAML text (e.g. `5`, `"Pending"`);
            None declares the field without a default, i.e. required. An empty string
            is the empty-string default, not "no default".
        pythonpath: Directory to import re-export modules from.

    Returns:
        The draft the field was added to.

    Raises:
        SLDBModelError: When the model is not registered.
        SLDBModelEditError: When the class is not found or already declares the field.
    """
    source = locate_model_source(store, model_name, pythonpath)
    default_value = _default_value(default)
    block = field_block(field_name, field_type, description, default is not None, default_value)
    updated = insert_field_block(source.editable_path, source.class_name, field_name, block)
    source.draft_path.write_text(updated, encoding="utf-8")
    _append_template(source, store, model_name, pythonpath, field_name, field_type, default is not None)
    return ModelDraft(model=model_name, draft_path=source.draft_path)


def remove_model_field(store: str | Path | None, model_name: str, field_name: str, pythonpath: str | None = None) -> ModelDraft:
    """Remove a field's declaration and template section from the model's draft.

    Args:
        store: The store registering the model (path, alias, or None to discover it).
        model_name: Registered model name.
        field_name: Name of the field to remove.
        pythonpath: Directory to import re-export modules from.

    Returns:
        The draft the field was removed from.

    Raises:
        SLDBModelError: When the model is not registered.
        SLDBModelEditError: When the class is not found or does not declare the field.
    """
    source = locate_model_source(store, model_name, pythonpath)
    updated = remove_field_block(source.editable_path, source.class_name, field_name)
    source.draft_path.write_text(updated, encoding="utf-8")
    _remove_template(source, field_name)
    return ModelDraft(model=model_name, draft_path=source.draft_path)


def _append_template(source, store, model_name: str, pythonpath: str | None, field_name: str, field_type: str, optional: bool) -> None:
    """Append the field's section to the draft's template, materializing it when inherited."""
    section = section_for_field(field_name, field_type, optional)
    path = source.draft_path
    if declares_template(path, source.class_name):
        template = append_section(read_template_literal(path, source.class_name), section)
        path.write_text(replace_template_literal(path, source.class_name, template), encoding="utf-8")
        return
    inherited = load_registered_model(open_store(store).store_path, model_name, pythonpath).model_type.__template__
    path.write_text(insert_template_assignment(path, source.class_name, append_section(inherited, section)), encoding="utf-8")


def _remove_template(source, field_name: str) -> None:
    """Drop the field's section from the draft's own template; leave an inherited one alone."""
    path = source.draft_path
    if not declares_template(path, source.class_name):
        return
    template = remove_field_section(read_template_literal(path, source.class_name), field_name)
    path.write_text(replace_template_literal(path, source.class_name, template), encoding="utf-8")


def _default_value(default: str | None):
    """The parsed default: an explicit empty string stays "", anything else parses as JSON/YAML."""
    if default is None:
        return None
    if default == "":
        return ""
    return parse_data_value(default)

