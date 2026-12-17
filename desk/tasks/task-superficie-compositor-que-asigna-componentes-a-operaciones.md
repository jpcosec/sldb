---
sldb:
  by: agent
  at: '2026-12-17T19:52:08Z'
  authority: generated
  via: save_document_payload
id: task-superficie-compositor-que-asigna-componentes-a-operaciones
status: draft
summary: ''
tags: []
current_node: ritual-execution
history: []
references: []
depends_on:
- task-superficie-maquina-de-guardado-en-xstate-y-quitar-prosemirror
pills: []
files: []
pointers: []
task_type: task.code
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# Superficie: compositor que asigna componentes a operaciones

## Rationale

_Explain why this task exists or the business driver behind it._

Trabajo del drawer superficie-como-contrato-de-editores (autorizado). Depende de la taxonomía de comandos.

## Goal

_Describe the concrete result this task must produce._

Cada operación de la taxonomía se asocia a un componente de surface mediante un documento de composición

## Scope

_State what is in scope and what is out of scope._

surface/src/core

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- cd surface && npm test

## Done When

_Name the observable condition that makes the task complete._

Una operación de ejemplo se monta por el compositor; test pasa
