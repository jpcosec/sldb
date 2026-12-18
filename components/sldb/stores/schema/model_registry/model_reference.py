"""Import a model class from its `module:ClassName` reference.

Moved here from `sldb.cli.model_utils` (removed 2026-11-30).
"""

from __future__ import annotations


from sldb.store.edge_index.inherited_fields import inherits_of
from sldb.store.edge_index.state_machine import machine_of
from sldb.stores.schema.model_registry.generated_package import fresh_generated_package
from sldb.stores.schema.model_registry.model_import import import_module_attr, setup_sys_path, translate_legacy
from sldb.core.exceptions import SLDBModelError
from sldb.models.structured_doc import StructuredNLDoc
from sldb.store.model_contract import doc_anchor_fields, indexed_fields

def resolve_model_ref(model_ref: str, pythonpath: str | None = None) -> type[StructuredNLDoc]:
    """Import the StructuredNLDoc subclass a model reference names.

    Args:
        model_ref: Reference of the form `module:ClassName` (the attribute may be dotted).
        pythonpath: Directory to import the module from, ahead of the working directory.

    Returns:
        The model class.

    Raises:
        SLDBModelError: When the reference is malformed, cannot be imported, does not
            name a StructuredNLDoc subclass, or its `__indexed__` names a field that does not
            exist or is not a scalar or a list of scalars, or its `__doc_anchors__` (or a field
            with the reserved `__anchor_state` suffix) is declared wrongly (GO07), or its
            `__inherits__` names a field it does not have or a mode that is not `union`/`first`, or
            its `__state_machine__` is declared wrongly (`state_machine.machine_of`).
    """
    if ":" not in model_ref:
        raise SLDBModelError("Model reference must use the form 'module:ClassName'.")
    setup_sys_path(pythonpath)
    module_name, attr_path = model_ref.split(":", 1)
    fresh_generated_package(module_name, pythonpath)
    obj = import_module_attr(translate_legacy(module_name), attr_path)
    if not isinstance(obj, type) or not issubclass(obj, StructuredNLDoc):
        raise SLDBModelError(f"'{model_ref}' is not a StructuredNLDoc subclass.")
    _check_declarations(obj)
    return obj


def _check_declarations(obj: type[StructuredNLDoc]) -> None:
    """Read every class-level declaration a model may carry, so a wrong one fails at import.

    Raises:
        SLDBModelError: `__indexed__`, `__doc_anchors__`, `__inherits__` or `__state_machine__`
            is declared wrongly.
    """
    indexed_fields(obj)
    doc_anchor_fields(obj)
    try:
        inherits_of(obj)
        machine_of(obj)
    except ValueError as exc:
        raise SLDBModelError(str(exc)) from exc


def same_model_class(ref_a: str, ref_b: str, pythonpath: str | None = None) -> bool:
    """Whether two references name one class: equal strings, or both import to the same object
    (`deskops.models.atom:AtomDoc` is `deskops.models:AtomDoc` when the package re-exports it)."""
    if ref_a == ref_b:
        return True
    try:
        return resolve_model_ref(ref_a, pythonpath) is resolve_model_ref(ref_b, pythonpath)
    except SLDBModelError:
        return False
