---
sldb:
  by: agent
  at: '2026-12-17T22:25:57Z'
  authority: generated
  via: save_document_payload
id: task-superficie-maquina-de-guardado-en-xstate-y-quitar-prosemirror
status: draft
summary: ''
tags: []
current_node: ritual-execution
history: []
references: []
depends_on:
- task-ad08-los-consumidores-migran-a-la-direccion-canonica
- task-ad09-retiro-de-las-escrituras-viejas-y-de-sldb-legacy
- task-borrar-un-documento-lleva-razon-y-revisa-sus-referencias
- task-el-lenguaje-de-reglas-tiene-predicados-sobre-el-actor
- task-sldb-serve-describe-sus-rutas-con-hydra-apidocumentation-generada-desde-las-rutas
- task-un-ancla-se-reubica-cuando-el-texto-se-mueve-y-su-cambio-de-estado-es-un-evento
- task-un-modelo-declara-sus-hooks-de-crear-cambiar-de-estado-y-borrar
- task-viewdoc-joins-resuelve-una-lista-de-ids-de-la-fila-contra-otra-seccion
- task-viewdoc-joins-sobre-la-fila-misma-resuelve-pills-y-atomos-heredados
- task-viewdoc-transitions-gates-une-holding-blocked-y-waiting-en-una-lista
pills: []
files: []
pointers: []
task_type: task.code
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# Superficie: máquina de guardado en XState y quitar ProseMirror

## Rationale

_Explain why this task exists or the business driver behind it._

Trabajo pendiente del drawer superficie-como-contrato-de-editores: la máquina común de proponer, aplicar y deshacer no existe en surface/src (sin xstate), y ProseMirror sigue en surface/package.json.

## Goal

_Describe the concrete result this task must produce._

La máquina de guardado de surface corre en XState y probada sin navegador; ProseMirror sale de surface/package.json

## Scope

_State what is in scope and what is out of scope._

surface/src y surface/package.json

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- cd surface && npm test

## Done When

_Name the observable condition that makes the task complete._

Tests de la máquina pasan sin navegador y surface/package.json no lista prosemirror
