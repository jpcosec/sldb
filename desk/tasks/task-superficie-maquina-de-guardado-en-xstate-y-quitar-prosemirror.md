---
sldb:
  by: agent
  at: '2026-12-17T19:51:33Z'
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
- task-el-rollback-tapa-el-error-original-y-restaura-el-log-del-residente
- task-kimunworkspacebridge-pierde-la-respuesta-de-kimun-models-check
- task-las-salidas-traen-address-junto-a-export-id-ad07-salidas-transicion
- task-sldb-serve-describe-sus-rutas-con-hydra-apidocumentation-generada-desde-las-rutas
- task-tres-expresiones-que-faltan-en-viewdoc-para-que-las-vistas-de-deskops-sean-solo-declaracion
- task-triar-las-seis-capacidades-que-deskops-necesita-de-sldb-como-capa-de-workflow
- task-un-comando-de-sldb-reescribe-los-source-id-y-target-id-viejos-de-los-relationdoc-a-la-direccion-cano
- task-verificar-que-apply-batch-sella-la-autoridad-por-lote-y-que-specir-no-hace-undo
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
