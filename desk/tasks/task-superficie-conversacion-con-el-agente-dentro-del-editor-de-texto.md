---
sldb:
  by: agent
  at: '2026-12-17T19:51:56Z'
  authority: generated
  via: save_document_payload
id: task-superficie-conversacion-con-el-agente-dentro-del-editor-de-texto
status: draft
summary: ''
tags: []
current_node: ritual-execution
history: []
references: []
depends_on:
- task-superficie-editor-de-texto-sobre-codemirror-con-segmentos-y-anclas-como-decoraciones
pills: []
files: []
pointers: []
task_type: task.code
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# Superficie: conversación con el agente dentro del editor de texto

## Rationale

_Explain why this task exists or the business driver behind it._

Trabajo del drawer superficie-como-contrato-de-editores (autorizado). Ya existe AssistantDock.tsx; falta montarlo dentro del editor de texto.

## Goal

_Describe the concrete result this task must produce._

El editor de texto muestra la conversación con el agente usando los componentes de chat de Astryx

## Scope

_State what is in scope and what is out of scope._

surface/src/app

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- cd surface && npm test

## Done When

_Name the observable condition that makes the task complete._

El dock de asistente aparece dentro del editor de texto y el test de la app pasa
