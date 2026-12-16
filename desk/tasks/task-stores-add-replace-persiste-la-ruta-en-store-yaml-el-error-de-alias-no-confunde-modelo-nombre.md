---
sldb:
  by: agent
  at: '2026-12-16T19:28:03Z'
  authority: generated
  via: create_document
id: task-stores-add-replace-persiste-la-ruta-en-store-yaml-el-error-de-alias-no-confunde-modelo-nombre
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

# stores add --replace persiste la ruta en store.yaml; el error de alias no confunde Modelo:nombre

## Rationale

_Explain why this task exists or the business driver behind it._

Nota de mepu reenviada por deskops (2026-12-16): --replace arregla la ruta del enlace en el indice pero store.yaml conserva la vieja; y 'no linked store named TaskCodeDoc' lee un ref Modelo:nombre como alias:ref.

## Goal

_Describe the concrete result this task must produce._

--replace escribe la ruta nueva tambien en store.yaml; una referencia Modelo:nombre a un documento no rastreado da un error de documento, no de alias de store.

## Scope

_State what is in scope and what is out of scope._

stores add --replace (declaracion en store.yaml) y los mensajes de doc_status.py y missing_target.py.

## Implementation Path

_Outline the expected implementation route or affected surface._

components/sldb/stores/

## Validation

_List the checks required before this task can close._

- test/components/sldb/stores/test_link_replace_and_ref_errors.py

## Done When

_Name the observable condition that makes the task complete._

Tras stores add --replace, store.yaml y el indice nombran la ruta nueva; un Modelo:nombre inexistente da 'Unknown document' que nombra el modelo, y un alias:ref con alias inexistente sigue dando el error de alias.
