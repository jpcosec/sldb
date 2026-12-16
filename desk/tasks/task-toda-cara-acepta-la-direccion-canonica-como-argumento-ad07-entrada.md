---
sldb:
  by: agent
  at: '2026-12-16T18:50:16Z'
  authority: generated
  via: create_document
id: task-toda-cara-acepta-la-direccion-canonica-como-argumento-ad07-entrada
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
from_drawer: desk/drawer/plans/direccion-unica-estructural-y-semantica/dag.yaml
---

# Toda cara acepta la direccion canonica como argumento (AD07, entrada)

## Rationale

_Explain why this task exists or the business driver behind it._

Medido el 2026-12-16: unos 20 argumentos de la CLI, sldb serve y sldb mcp (docs exists, edges referrers, rules explain, graph path, fields/sections/ast, /document, /edges/referrers, read_document, las primitivas) aceptan solo Model:name o docs/... y rechazan st/Model/name.

## Goal

_Describe the concrete result this task must produce._

Un solo parser de documento (cualquier escritura -> st/Model/name) en la primera linea de cada argumento de documento de las tres caras; la salida no cambia en esta tarea.

## Scope

_State what is in scope and what is out of scope._

Argumentos de documento, seccion y campo de bases/sldb/cli, bases/sldb/serve y bases/sldb/mcp; el parser en sldb.api. Las salidas (export_id, docs/...) quedan para la segunda parte, coordinada con AD08.

## Implementation Path

_Outline the expected implementation route or affected surface._

components/sldb/store/edge_index/, bases/sldb/cli/, bases/sldb/serve/, bases/sldb/mcp/

## Validation

_List the checks required before this task can close._

- test/bases/sldb/test_faces_accept_canonical_address.py

## Done When

_Name the observable condition that makes the task complete._

Un test por cara pasa st/Model/name, store:st/Model/name y Model:name a cada argumento de documento medido y todos resuelven el mismo documento.
