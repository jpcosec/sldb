---
sldb:
  by: agent
  at: '2026-12-11T23:03:23Z'
  authority: generated
  via: create_document
id: task-una-ruta-de-archivo-versionado-puede-ser-extremo-de-un-relationdoc-file-path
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
from_drawer: desk/drawer/tasks/task-una-ruta-de-archivo-versionado-no-es-extremo-v-lido-de-relationdoc-deskops-atoms-citations-no-puede-registrar-citas-como-aristas.md
---

# Una ruta de archivo versionado puede ser extremo de un RelationDoc (file:<path>)

## Rationale

_Explain why this task exists or the business driver behind it._

deskops atoms citations registra citas código→átomo como RelationDoc con source = ruta del archivo, pero el índice de aristas las descarta: «source <ruta> is not a tracked document» (src/sldb/store/edge_index/resolve.py:66, patrón en src/sldb/store/edge_index/edge_problem.py:13), y edges_to no devuelve nada.

## Goal

_Describe the concrete result this task must produce._

Existe un tipo de nodo para archivos versionados (p. ej. file:<path>) válido como extremo de RelationDoc, o la forma que sldb prefiera para colgar una arista de un archivo del repo, y edges check deja de marcar esas citas como inválidas.

## Scope

_State what is in scope and what is out of scope._

Entra: la resolución de extremos en el índice de aristas y el chequeo de edges. No entra: que deskops corra atoms citations --write en repos reales (lo hará cuando esto exista) ni trackear los archivos como documentos.

## Implementation Path

_Outline the expected implementation route or affected surface._

src/sldb/store/edge_index/resolve.py, src/sldb/store/edge_index/edge_problem.py

## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/store/test_edges_follow_the_contract.py tests/store/test_edge_evidence.py

## Done When

_Name the observable condition that makes the task complete._

Un RelationDoc con source file:<ruta> y target AtomDoc:<id> pasa edges check y edges_to(AtomDoc:<id>, cited_by) lo devuelve.
