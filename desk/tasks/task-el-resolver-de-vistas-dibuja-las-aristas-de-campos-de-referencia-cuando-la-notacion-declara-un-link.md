---
sldb:
  by: agent
  at: '2026-12-12T09:50:05Z'
  authority: generated
  via: create_document
id: task-el-resolver-de-vistas-dibuja-las-aristas-de-campos-de-referencia-cuando-la-notacion-declara-un-link
status: draft
summary: ''
tags: []
current_node: ritual-execution
history: []
references: []
depends_on: []
pills: []
files: []
pointers: []
task_type: task.code
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# El resolver de vistas dibuja las aristas de campos de referencia cuando la notación declara un link para ellas

## Rationale

_Explain why this task exists or the business driver behind it._

specIR sembró la notación de capas (2bcff4d) y una arista que sale de un campo de referencia (StateDoc.entity, link state-of) no se dibuja: el resolver de vistas solo dibuja RelationDocs (nota 20261212-064654-suggestion-el-resolver-de-vistas-no-dibuja-aristas-de-campos-de-referencia-solo-relationdocs).

## Goal

_Describe the concrete result this task must produce._

Una vista resuelta con evaluate_projection_view incluye la arista de un campo de referencia cuando la notación declara un link para esa relación, igual que una de RelationDoc.

## Scope

_State what is in scope and what is out of scope._

Entra: el resolver de vistas y cómo se cruza el link de la notación con las aristas de referencia del EdgeIndex. No entra: cambiar cómo se declaran las referencias en los modelos.

## Implementation Path

_Outline the expected implementation route or affected surface._

src/sldb/api/notations/resolve_view.py

## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/notations tests/api/test_views.py

## Done When

_Name the observable condition that makes the task complete._

Un test con un modelo sintético que referencia otro documento y una notación con link para esa relación ve la arista en la vista resuelta, y falla sin el cambio.
