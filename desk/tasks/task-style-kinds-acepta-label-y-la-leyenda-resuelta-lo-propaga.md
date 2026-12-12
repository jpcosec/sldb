---
sldb:
  by: agent
  at: '2026-12-12T23:27:32Z'
  authority: generated
  via: create_document
id: task-style-kinds-acepta-label-y-la-leyenda-resuelta-lo-propaga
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

# style.kinds acepta label y la leyenda resuelta lo propaga

## Rationale

_Explain why this task exists or the business driver behind it._

Nota 20261212-202705-suggestion-style-kinds-acepta-label-y-la-leyenda-resuelta-lo-propaga de graph_ui: la leyenda de Specs muestra el label de cada kind si llega (graph_ui d8113b4, pedido de MEPU), pero sldb lo descarta: STYLE_KEYS=(fill,stroke,icon) lo tira en spec_style_kinds, KindStyle (extra=forbid) lo rechaza y legend._kind_entry nunca lo copia.

## Goal

_Describe the concrete result this task must produce._

Una spec puede poner label en style.kinds y una notación en KindStyle; la entrada de kind de la leyenda resuelta trae ese label. No es una propiedad visual: va aparte de fill/stroke/icon.

## Scope

_State what is in scope and what is out of scope._

Entra: spec_sync_constants, kind_style.KindStyle (label opcional), legend._kind_entry, tests sintéticos. No entra: graph_ui.

## Implementation Path

_Outline the expected implementation route or affected surface._

src/sldb/notations/kind_style.py, src/sldb/notations/legend.py

## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/notations

## Done When

_Name the observable condition that makes the task complete._

Test: una spec con style.kinds.{k}.label y una notación con KindStyle.label; la leyenda resuelta trae label en su entrada de kind; sin label no cambia nada. Falla sin el cambio.
