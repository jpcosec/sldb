---
sldb:
  by: agent
  at: '2026-12-15T17:25:17Z'
  authority: generated
  via: create_document
id: task-sldb-api-da-el-snapshot-de-grafo-en-formato-networkx-como-payload-no-solo-como-archivo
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

# sldb.api da el snapshot de grafo en formato NetworkX como payload, no solo como archivo

## Rationale

_Explain why this task exists or the business driver behind it._

Not provided.

## Goal

_Describe the concrete result this task must produce._

Pedido de deskops (2026-12-15): save_graph_snapshot(snapshot, path) solo escribe a archivo; deskops lo necesita como dict para guardarlo con save_derived y hoy pasa por un temporal (deskops/ops/graph/export.py). Agregar sldb.api.graph_snapshot_networkx(snapshot) -> dict (node-link, lo mismo que escribe save_graph_snapshot) y que save_graph_snapshot lo use, sin duplicar la conversión.

## Scope

_State what is in scope and what is out of scope._

El módulo del snapshot de grafo, la fachada sldb.api, command-taxonomy.md, tests.

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- python -m pytest -q test/components/sldb/api test/project/test_command_taxonomy.py

## Done When

_Name the observable condition that makes the task complete._

graph_snapshot_networkx(snapshot) devuelve el mismo contenido que save_graph_snapshot escribe (test que lo compara); save_graph_snapshot usa esa función
