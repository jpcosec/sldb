---
sldb:
  by: agent
  at: '2026-12-15T08:26:57Z'
  authority: generated
  via: create_document
id: task-sldb-serve-ofrece-proponer-aplicar-y-deshacer-por-http-con-un-veredicto-comun-admite-cors-declarado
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

# sldb serve ofrece proponer, aplicar y deshacer por HTTP con un veredicto común, admite CORS declarado y el cliente de surface los usa

## Rationale

_Explain why this task exists or the business driver behind it._

Not provided.

## Goal

_Describe the concrete result this task must produce._

Nota 20261215-050407-suggestion-el-editor-de-grafo-de-graph-ui-como-caso-del-contrato-lo-que-le-falta-a-surface (graph_ui, puntos 2 y 5). Decidido (JP delegó): (2) serve suma POST /changes/propose, /changes/apply y /changes/undo, que llaman a las mismas operaciones que las primitivas MCP de propuesta, aplicación y deshacer (una sola implementación), y devuelven un veredicto común {status: accepted|rejected|conflict, reason, version}; el SldbClient de surface suma propose, apply y undo con ese tipo, que consume la máquina saveFlow. (5) serve admite CORS solo para orígenes declarados (--cors-origin repetible, o en store.yaml); sin declarar, ninguno. Va después de la tarea del núcleo de surface (tocan el mismo cliente) y sobre la migración a Polylith.

## Scope

_State what is in scope and what is out of scope._

La base cli (serve) y la operación compartida con mcp; surface/src/core/client.ts y tipos; command-taxonomy.md; tests de serve y de vitest.

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- python -m pytest -q test/bases/sldb/cli && cd surface && npm test

## Done When

_Name the observable condition that makes the task complete._

Proponer, aplicar y deshacer un cambio por HTTP devuelve el veredicto común y deja el store igual que por MCP; una petición desde un origen declarado lleva Access-Control-Allow-Origin y una de otro no; el cliente de surface cubre las tres
