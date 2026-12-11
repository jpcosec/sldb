---
sldb:
  by: agent
  at: '2026-12-11T23:03:42Z'
  authority: generated
  via: create_document
id: task-decidir-si-un-enlace-del-texto-destino-es-una-arista-del-grafo-y-que-el-indice-lo-refleje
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
task_type: task.decision
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# Decidir si un enlace del texto ([[destino]]) es una arista del grafo, y que el índice lo refleje

## Rationale

_Explain why this task exists or the business driver behind it._

Los enlaces del texto los lee solo src/sldb/links (usado por docs recover/compose/batch, lint y move) y el índice de aristas no los tiene, así que una consulta al grafo no los ve; tools/check_axes.py --units marca links como capacidad sin superficie.

## Goal

_Describe the concrete result this task must produce._

Una decisión escrita de JP sobre si [[destino]], [predicado:: [[destino]]] e ![[doc]] son aristas; si lo son, el índice de aristas los incluye con su predicado; si no, queda escrito dónde viven y quién los consume.

## Scope

_State what is in scope and what is out of scope._

Entra: la decisión y, si es afirmativa, la ingesta en el índice (src/sldb/store/edge_index/). No entra: cambiar la sintaxis de los enlaces en el texto.

## Implementation Path

_Outline the expected implementation route or affected surface._

src/sldb/links/composer.py, src/sldb/store/edge_index/resolve.py, tools/check_axes.py

## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/store/test_edges_follow_the_contract.py

## Done When

_Name the observable condition that makes the task complete._

La decisión está escrita en docs/architecture/ y, si es afirmativa, edges-of o una consulta equivalente devuelve un enlace escrito a mano en el texto.
