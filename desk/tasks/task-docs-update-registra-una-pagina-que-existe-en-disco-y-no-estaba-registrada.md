---
sldb:
  by: agent
  at: '2026-12-14T20:45:33Z'
  authority: generated
  via: create_document
id: task-docs-update-registra-una-pagina-que-existe-en-disco-y-no-estaba-registrada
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

# docs update registra una página que existe en disco y no estaba registrada

## Rationale

_Explain why this task exists or the business driver behind it._

Not provided.

## Goal

_Describe the concrete result this task must produce._

Nota desk/inbox/20261212-052230 (antonia-lab): docs update falla con 'Doc <ruta> not found' cuando la página existe en disco pero no está registrada. Que la registre, o que el error diga que falta docs track.

## Scope

_State what is in scope and what is out of scope._

src/sldb (docs update), test con un store sintético.

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/api

## Done When

_Name the observable condition that makes the task complete._

docs update sobre una página no registrada que existe en disco la registra y actualiza, o falla nombrando docs track
