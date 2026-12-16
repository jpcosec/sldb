---
sldb:
  by: agent
  at: '2026-12-16T19:22:36Z'
  authority: generated
  via: create_document
id: task-las-salidas-traen-address-junto-a-export-id-ad07-salidas-transicion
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

# Las salidas traen address junto a export_id (AD07 salidas, transicion)

## Rationale

_Explain why this task exists or the business driver behind it._

w6Y:p8 (specIR, graph_ui) propone una transicion: las salidas traen la direccion canonica en address ademas de export_id; cada consumidor migra a address y despues sldb retira export_id (AD09).

## Goal

_Describe the concrete result this task must produce._

Toda salida JSON de la CLI, sldb serve y sldb mcp que trae export_id trae tambien address (st/Model/name, store:st/Model/name).

## Scope

_State what is in scope and what is out of scope._

Filas de select_documents y sus consumidores (docs select, views list, /docs/select, MCP select), /document y segments, graph get, stores semantic-export, primitivas. El texto para humanos no cambia en esta tarea.

## Implementation Path

_Outline the expected implementation route or affected surface._

components/sldb/stores/, bases/sldb/cli/, bases/sldb/mcp/

## Validation

_List the checks required before this task can close._

- test/bases/sldb/test_outputs_carry_address.py

## Done When

_Name the observable condition that makes the task complete._

Un test por cara recorre las salidas JSON medidas y en cada una donde hay export_id hay address igual a doc_node_id(export_id).
