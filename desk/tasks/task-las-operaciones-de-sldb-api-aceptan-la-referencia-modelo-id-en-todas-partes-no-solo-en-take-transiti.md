---
sldb:
  by: agent
  at: '2026-12-16T01:26:32Z'
  authority: generated
  via: create_document
id: task-las-operaciones-de-sldb-api-aceptan-la-referencia-modelo-id-en-todas-partes-no-solo-en-take-transiti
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

# Las operaciones de sldb.api aceptan la referencia Modelo:id en todas partes, no solo en take_transition

## Rationale

_Explain why this task exists or the business driver behind it._

Not provided.

## Goal

`take_transition(store, 'TaskDoc:x')` funciona pero `Transaction.update('TaskDoc:x', ...)` responde Doc not found. Resultado: una sola resolución de referencias (nombre, ruta o Modelo:id) usada por todas las operaciones de documento de sldb.api.



## Scope

Dentro: la resolución común y sus usos en Transaction (update, delete, relaciones) y las demás operaciones de documento de la API. Fuera: cambiar el formato de las referencias.



## Implementation Path

Origen: nota 20261215-222535 (núcleo de deskops2 armado solo con sldb.api). Tests con stores y paquetes sintéticos, nunca un desk real.



## Validation

_List the checks required before this task can close._

- un test por operación de documento con las tres formas de referencia
- pasan API, taxonomía, código limpio, capas y ejes

## Done When

_Name the observable condition that makes the task complete._

El hueco ya no existe en sldb main y deskops2 puede quitar su rodeo.
