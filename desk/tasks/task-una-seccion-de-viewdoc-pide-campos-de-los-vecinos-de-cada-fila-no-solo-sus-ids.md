---
sldb:
  by: agent
  at: '2026-12-16T10:33:40Z'
  authority: generated
  via: create_document
id: task-una-seccion-de-viewdoc-pide-campos-de-los-vecinos-de-cada-fila-no-solo-sus-ids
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

# Una sección de ViewDoc pide campos de los vecinos de cada fila, no solo sus ids

## Rationale

_Explain why this task exists or the business driver behind it._

deskops2 (R6) corre sus vistas con run_view y le quedan 562 líneas de Python que solo dan forma al resultado (nota de deskops2 20261216-072719); con los puntos 1 a 4 bajarían a unas 220. El punto 5 ya entró (ebac2ad6e: `version` por fila).

## Goal

Una clave de fila que hoy trae vecinos (`row_neighbours`) puede declarar `fields: [...]` y entonces cada vecino viene como `{export_id, version, fields}` en vez de un id suelto (nota de deskops2 20261216-072719, punto 1). Sin `fields`, la forma de hoy no cambia.



## Scope

_State what is in scope and what is out of scope._

components/sldb/views (view_edges, run_view) y el modelo ViewDoc; docs/architecture/views.md. No toca el selector ni el lenguaje de reglas.


## Implementation Path

_Outline the expected implementation route or affected surface._

Los campos del vecino salen de la proyección del índice como los de la fila; un campo fuera de la proyección se lee del documento, igual que `row_of`.


## Validation

_List the checks required before this task can close._

- test/components/sldb/views: una sección con vecinos que pide campos los trae; sin `fields` la salida es idéntica a la de hoy; el revision sigue cubriendo a los vecinos.

## Done When

_Name the observable condition that makes the task complete._

Las vistas de deskops2 que lo usan quitan ese Python de forma y deskops2 lo confirma por nota.
