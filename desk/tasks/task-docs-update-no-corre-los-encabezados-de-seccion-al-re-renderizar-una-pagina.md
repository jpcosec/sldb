---
sldb:
  by: agent
  at: '2026-12-14T20:45:24Z'
  authority: generated
  via: create_document
id: task-docs-update-no-corre-los-encabezados-de-seccion-al-re-renderizar-una-pagina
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
task_type: task.debug
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# docs update no corre los encabezados de sección al re-renderizar una página

## Rationale

_Explain why this task exists or the business driver behind it._

Not provided.

## Goal

_Describe the concrete result this task must produce._

Nota desk/inbox/20261212-052128 (antonia-lab, sldb 0.1.15): docs show --format json y luego docs update con el mismo payload (cambiando solo un campo) re-renderiza con el contenido de cada sección bajo el título de la sección siguiente de la plantilla.

## Scope

_State what is in scope and what is out of scope._

src/sldb (render de plantillas), test de ida y vuelta con un modelo sintético de varias secciones.

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/api

## Done When

_Name the observable condition that makes the task complete._

show → update con el mismo payload deja la página idéntica byte a byte
