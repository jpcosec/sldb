---
sldb:
  by: agent
  at: '2026-12-17T21:59:26Z'
  authority: generated
  via: create_document
id: task-viewdoc-joins-sobre-la-fila-misma-resuelve-pills-y-atomos-heredados
status: draft
summary: ''
tags: []
current_node: ritual-execution
history: []
references: []
depends_on:
- task-viewdoc-joins-resuelve-una-lista-de-ids-de-la-fila-contra-otra-seccion
pills: []
files: []
pointers: []
task_type: task.code
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# ViewDoc: joins sobre la fila misma resuelve pills y átomos heredados

## Rationale

_Explain why this task exists or the business driver behind it._

Decisión de task-tres-expresiones-que-faltan-en-viewdoc (pedido de deskops, R6): la herencia de pills y átomos es el mismo joins.

## Goal

_Describe the concrete result this task must produce._

joins acepta over: self, unresolved: skip y also: {section, from_field, source}. Cada entrada es {export_id, source, fields}; also suma las filas de la otra sección que no estén ya (por export_id) con su source

## Scope

_State what is in scope and what is out of scope._

view_joins.py; el resolutor de referencias (export_id, id, name, path, stem, tras el último ':') lo puede reusar within by sin cambiar su resultado. Ejemplo: pills__effective [P1, desk/pills/p2.md, Pill:p3] y pills del board [P1, P4] -> P1, p2, p3 con source task y P4 con source board; el átomo A9 que no resuelve no sale y no da error

## Implementation Path

_Outline the expected implementation route or affected surface._

components/sldb/views/view_joins.py, docs/architecture/views.md

## Validation

_List the checks required before this task can close._

- python -m pytest -q test/components/sldb/views

## Done When

_Name the observable condition that makes the task complete._

El ejemplo de pills y átomos da P1, p2, p3 (task) y P4 (board), sin duplicados y sin error por A9
