"""`sldb.api.run_view(store, name, params)`: a composed ViewDoc evaluated (GD25).

Every section selects its rows (GD23) and adds what it declares: neighbours (`edges`), the
findings of named RuleDocs (`rules`), the holding and blocked edges (`transitions`), grouped
by `group_by` in the order of `group_order`, or nested inside another section's rows
(`within`). Nothing comes from code the consumer
registers (DA1): a fact sldb does not derive is a document the view reads like any other.
The result carries a `revision` that moves whenever something it read moves (q16)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from sldb.stores.open_store import open_store
from sldb.models.notation.view_doc import ViewDoc
from sldb.views.view_given import view_of
from sldb.views.view_reading import ViewReading
from sldb.views.view_rules import named_rules, row_findings
from sldb.views.view_edges import row_neighbours
from sldb.views.view_links import view_needs_linked
from sldb.views.view_groups import grouped
from sldb.views.view_revision import revision
from sldb.views.view_rows import document_versions, projected, resolve_params, section_rows
from sldb.views.view_transitions import row_transitions
from sldb.views.view_joins import apply_joins
from sldb.views.view_within import nest_sections


def run_view(store: str | Path | None, name: str | ViewDoc | dict[str, Any], params: dict[str, str] | None = None) -> dict[str, Any]:
    """The view `name` (a stored ViewDoc's name, or a ViewDoc / its payload, which is run
    without being stored) evaluated with `params`: `{view, params, revision, sections}`, each
    section `{rows: [...]}` or, with `group_by`, `{groups: [{value, rows}]}`; each row
    `{export_id, model, name, path, fields}` plus the keys its section declares (q17).

    Raises:
        SLDBDocumentTargetError: No such ViewDoc (local, or in a linked store: then read from
            that store's root and evaluated over this one, H9), several linked ViewDocs share
            the name, or a section names a RuleDoc the store lacks.
        SLDBValidationError: The view has no sections (a projection view), a param is not
            declared, required and absent, or not a string.
    """
    reading = ViewReading(open_store(store, mode="readonly").store_path)
    view, node = view_of(reading, name)
    values = resolve_params(view, dict(params or {}))
    if view_needs_linked(reading.store_path, view, values, reading.index):
        reading.widen()
    sections = {section.key: run_section(reading, view, section, values) for section in view.sections}
    apply_joins(view, sections)
    nest_sections(reading, view, sections)
    stamp = revision(reading.store_path, reading.index, reading.rows, node, reading.rule_ids)
    return {"view": view.name, "params": values, "revision": stamp, "sections": sections}


def run_section(reading: "ViewReading", view: Any, section: Any, values: dict[str, str]) -> dict[str, Any]:
    rows = section_rows(reading.store_path, reading.index, section, values, reading.payloads_for)
    rules = named_rules(reading.rules(), view.name, section.key, section.rules) if section.rules else []
    reading.rule_ids += [rule["id"] for rule in rules]
    versions = document_versions(reading.store_path) if any(edge.fields for edge in section.edges) else {}
    for row in rows:
        reading.rows.add(row["export_id"])
        add_row_keys(reading, section, rules, row, versions)
    return {"groups": grouped(rows, section.group_by, section.group_order)} if section.group_by else {"rows": rows}


def add_row_keys(reading: "ViewReading", section: Any, rules: list[dict[str, Any]], row: dict[str, Any], versions: dict[str, str] | None = None) -> None:
    for edge in section.edges:
        neighbours = row_neighbours(reading.index, reading.project(), row, edge, reading.tracked, reading.payloads_for, versions or {})
        row[edge.row_key()] = neighbours
        if edge.fields:
            reading.rows.update(neighbour["export_id"] for neighbour in neighbours)
    if section.rules:
        row["findings"] = row_findings(reading.rules(), rules, row["export_id"])
    if section.transitions:
        subject = projected(reading.index, row["export_id"])
        row.update(row_transitions(reading.index, reading.transition_rules(), row["export_id"], subject, section.transitions))
