---
sldb:
  by: agent
  at: '2026-12-17T18:28:55Z'
  authority: generated
  via: create_document
id: task-el-rollback-tapa-el-error-original-y-restaura-el-log-del-residente
status: draft
summary: ''
tags: []
current_node: ritual-execution
history: []
references: []
depends_on: []
pills: []
files: []
pointers:
- 'code:components/sldb/store/io/rollback.py::'
task_type: task.debug
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# El rollback tapa el error original y restaura el log del residente

## Rationale

_Explain why this task exists or the business driver behind it._

Alerta de specIR (inbox 20261217-115520): al crear un documento con tag de namespace inexistente (plan:modelo-coherente), la escritura falla con 'Rollback incomplete; not restored: .sldb_cache/resident/<hash>.log' y oculta la causa; sin el tag pasa.

## Goal

_Describe the concrete result this task must produce._

El error que se muestra es la causa real; el rollback no intenta restaurar logs de cache del residente

## Scope

_State what is in scope and what is out of scope._

components/sldb/store/io/rollback.py y el camino de escritura que lo invoca

## Implementation Path

_Outline the expected implementation route or affected surface._

components/sldb/store/io/rollback.py

## Validation

_List the checks required before this task can close._

- python -m pytest -q test/components/sldb/store

## Done When

_Name the observable condition that makes the task complete._

Un test con tag de namespace inexistente muestra la causa original en el mensaje y el rollback no toca .sldb_cache
