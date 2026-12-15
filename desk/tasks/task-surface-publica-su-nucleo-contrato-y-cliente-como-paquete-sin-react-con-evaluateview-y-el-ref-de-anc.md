---
sldb:
  by: agent
  at: '2026-12-15T08:26:51Z'
  authority: generated
  via: create_document
id: task-surface-publica-su-nucleo-contrato-y-cliente-como-paquete-sin-react-con-evaluateview-y-el-ref-de-anc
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

# surface publica su núcleo (contrato y cliente) como paquete sin React, con evaluateView y el ref de ancla de un elemento de grafo

## Rationale

_Explain why this task exists or the business driver behind it._

Not provided.

## Goal

_Describe the concrete result this task must produce._

Nota 20261215-050407-suggestion-el-editor-de-grafo-de-graph-ui-como-caso-del-contrato-lo-que-le-falta-a-surface (graph_ui, puntos 1, 3 y 4). Decidido (JP delegó): (1) SldbClient suma evaluateView(view) contra GET /views/projection/evaluate (ya existe en serve), con el tipo EvaluatedView que refleja lo que la ruta devuelve hoy. (3) El contrato y el cliente (surface/src/core) se publican como paquete propio @sldb/surface-core, sin dependencia de React (sirve a React 18 de surface y a React 19 de graph_ui), ESM con tipos, construido desde el workspace de surface; @sldb/surface pasa a consumirlo. (4) El ref de un ancla sobre un elemento de grafo tiene la misma forma que el de texto: <ruta del documento>#node/<id> o #edge/<id>; surface/src/core/anchors.ts lo arma y lo parsea, y sldb.api.parse_anchor_ref lo acepta (si hace falta, se anota para la tarea de serve). No se toca serve en esta tarea.

## Scope

_State what is in scope and what is out of scope._

surface/ (paquete core, client.ts, anchors.ts, tipos, build), sus tests de vitest.

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- cd surface && npm test

## Done When

_Name the observable condition that makes the task complete._

evaluateView devuelve una vista evaluada en un test contra el servidor de prueba; @sldb/surface-core se construye sin React y @sldb/surface lo importa; un ref doc#node/x se arma y se parsea
