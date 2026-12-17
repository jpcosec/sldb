---
sldb:
  by: agent
  at: '2026-12-17T19:51:45Z'
  authority: generated
  via: save_document_payload
id: task-superficie-editor-de-texto-sobre-codemirror-con-segmentos-y-anclas-como-decoraciones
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

# Superficie: editor de texto sobre CodeMirror con segmentos y anclas como decoraciones

## Rationale

_Explain why this task exists or the business driver behind it._

Trabajo del drawer superficie-como-contrato-de-editores (autorizado). Depende de la máquina de guardado en XState.

## Goal

_Describe the concrete result this task must produce._

Editor de texto de sldb sobre CodeMirror que muestra segmentos del documento y anclas como decoraciones

## Scope

_State what is in scope and what is out of scope._

surface/src/react/editors

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- cd surface && npm test

## Done When

_Name the observable condition that makes the task complete._

El editor carga un documento en segmentos y muestra las anclas; test de render pasa
