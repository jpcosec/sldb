---
sldb:
  by: agent
  at: '2026-12-16T10:33:51Z'
  authority: generated
  via: create_document
id: task-un-viewdoc-anida-secciones-las-filas-de-una-seccion-llevan-adentro-las-de-otra-unidas-por-una-arista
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

# Un ViewDoc anida secciones: las filas de una sección llevan adentro las de otra unidas por una arista o un campo

## Rationale

_Explain why this task exists or the business driver behind it._

deskops2 (R6) corre sus vistas con run_view y le quedan 562 líneas de Python que solo dan forma al resultado (nota de deskops2 20261216-072719); con los puntos 1 a 4 bajarían a unas 220. El punto 5 ya entró (ebac2ad6e: `version` por fila).

## Goal

Una sección declara `within: {section, by}` y sus filas salen dentro de cada fila de la otra sección, unidas por una relación o un campo de referencia (nota de deskops2 20261216-072719, punto 3: las fases del board con sus tareas adentro).



## Scope

_State what is in scope and what is out of scope._

components/sldb/views (run_view, view_groups) y el modelo ViewDoc. Un nivel de anidamiento primero; más niveles solo si salen gratis.


## Implementation Path

_Outline the expected implementation route or affected surface._

La sección anidada se evalúa una vez y se reparte por la clave de unión; una fila sin padre queda en una lista aparte, no se pierde.


## Validation

_List the checks required before this task can close._

- test/components/sldb/views: board sintético con fases y tareas; la fila sin padre aparece; el revision cubre ambas secciones; docs/architecture/views.md.

## Done When

_Name the observable condition that makes the task complete._

Las vistas de deskops2 que lo usan quitan ese Python de forma y deskops2 lo confirma por nota.
