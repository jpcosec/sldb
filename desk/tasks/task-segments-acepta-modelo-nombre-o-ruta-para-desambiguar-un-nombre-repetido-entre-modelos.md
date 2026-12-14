---
sldb:
  by: agent
  at: '2026-12-14T20:44:53Z'
  authority: generated
  via: create_document
id: task-segments-acepta-modelo-nombre-o-ruta-para-desambiguar-un-nombre-repetido-entre-modelos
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

# segments acepta Modelo:nombre o ruta para desambiguar un nombre repetido entre modelos

## Rationale

_Explain why this task exists or the business driver behind it._

Not provided.

## Goal

_Describe the concrete result this task must produce._

Nota desk/inbox/20261211-170739 (antonia-lab): GET /document/segments?id=<nombre> devuelve 422 cuando el nombre existe en dos modelos y no acepta Modelo:nombre ni la ruta. Además /edges/referrers no cuenta los enlaces Markdown [texto](../x.md) como aristas (los enlaces [[x]] sí, desde 713f4e61d); decidir y documentar si un enlace Markdown a otro documento del store es arista.

## Scope

_State what is in scope and what is out of scope._

src/sldb (segments en API y serve), test con dos modelos que comparten nombre.

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/serve tests/api

## Done When

_Name the observable condition that makes the task complete._

segments resuelve Modelo:nombre y una ruta; un nombre ambiguo responde con los candidatos
