---
sldb:
  by: agent
  at: '2026-12-18T00:45:14Z'
  authority: generated
  via: save_document_payload
id: task-ad09-retiro-de-las-escrituras-viejas-y-de-sldb-legacy
status: draft
summary: ''
tags: []
current_node: ritual-execution
history: []
references: []
depends_on:
- task-ad08-los-consumidores-migran-a-la-direccion-canonica
- task-un-comando-de-sldb-reescribe-los-source-id-y-target-id-viejos-de-los-relationdoc-a-la-direccion-cano
pills: []
files: []
pointers: []
task_type: task.code
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# AD09: retiro de las escrituras viejas y de sldb legacy

## Rationale

_Explain why this task exists or the business driver behind it._

Parte de direccion-unica (dag AD09). Espera a AD08.

## Goal

_Describe the concrete result this task must produce._

Quitar la normalización de las cuatro escrituras viejas, el grupo legacy y los alias en singular

## Scope

_State what is in scope and what is out of scope._

components/sldb/store, bases/sldb/cli, test/

## Implementation Path

_Outline the expected implementation route or affected surface._

Incluye las anclas a documento: desde la rama doc-anchor-canonical un ancla se escribe doc:[store:]st/Modelo/nombre y doc:Modelo:nombre se sigue leyendo; AD09 la vuelve un error que nombra la forma canónica (components/sldb/models/doc_anchor_value.py, _FORM). deskops escribe doc:Modelo:nombre en los recibos y en el needle de la vista task, y lo migra en su tarea de AD08.

## Validation

_List the checks required before this task can close._

- python -m pytest -q test/components/sldb/store test/bases/sldb/cli

## Done When

_Name the observable condition that makes the task complete._

grep de sldb://, st.{ y docs/<Modelo>/ en components/ no encuentra código que las lea; el árbol de la CLI no tiene legacy
