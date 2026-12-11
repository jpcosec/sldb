---
sldb:
  by: agent
  at: '2026-12-11T02:30:51Z'
  authority: generated
  via: create_document
id: task-stores-check-detecta-y-arregla-rutas-absolutas-de-maquina-en-campos-de-referencia-pedido-c6-de-desko
status: draft
summary: ''
tags: []
current_node: ritual-execution
history: []
references: []
depends_on: []
pills: []
files: []
pointers:
- doc:InboxNoteDoc:20261125-143748-suggestion-c6-chequeo-y-arreglo-de-rutas-absolutas-en-campos-de-referencia
task_type: task.code
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# stores check detecta y arregla rutas absolutas de máquina en campos de referencia (pedido C6 de deskops)

## Rationale

_Explain why this task exists or the business driver behind it._

deskops/absolute_paths.py (326 líneas) hace algo genérico que es de sldb (nota 20261125-143748).

## Goal

_Describe the concrete result this task must produce._

stores check reporta una ruta absoluta de máquina en un campo de referencia y un arreglo la reescribe resolviendo por el nombre del store en el catálogo.

## Scope

_State what is in scope and what is out of scope._

Entra: el hallazgo en stores check, el arreglo y sus tests sintéticos. Sale: borrar absolute_paths.py de deskops.

## Implementation Path

_Outline the expected implementation route or affected surface._

Partir de deskops/absolute_paths.py como especificación; resolver con link_path.resolve_link y el catálogo.

## Validation

_List the checks required before this task can close._

- test sintético del hallazgo y del arreglo

## Done When

_Name the observable condition that makes the task complete._

Un store sintético con una referencia absoluta da el hallazgo y el arreglo la deja relativa o por nombre.
