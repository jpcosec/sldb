---
sldb:
  by: agent
  at: '2026-12-11T23:03:21Z'
  authority: generated
  via: create_document
id: task-selfdoc-python-scan-ve-modulos-sin-simbolos-imports-anidados-y-reexportes-y-puede-emitir-el-grafo-si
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
from_drawer: desk/drawer/tasks/task-selfdoc-python-scan-modulos-sin-simbolos-imports-anidados-reexportes-y-repos-hermanos.md
---

# selfdoc python-scan ve módulos sin símbolos, imports anidados y reexportes, y puede emitir el grafo sin trackear

## Rationale

_Explain why this task exists or the business driver behind it._

Al armar un mapa de código faltó: (1) un módulo sin clases ni funciones (un __init__ que solo reexporta) no aparece; (2) solo se ven imports de nivel de módulo; (3) no resuelve reexportes (from data import SqlStore queda en data/__init__, no en data/store.py); (4) --source-root tiene que estar dentro del proyecto del store; (5) para el grafo node-link hay que usar python-sync y trackear un documento por símbolo.

## Goal

_Describe the concrete result this task must produce._

python-scan incluye nodos de módulo para todo .py aunque no tenga símbolos, ve imports anidados, resuelve reexportes (incluidos los perezosos por mapa de nombres) y acepta --graph-output sin trackear, con repos hermanos vía su propio store.

## Scope

_State what is in scope and what is out of scope._

Entra: el escáner (src/sldb/selfdoc/python_scanner.py) y la salida de grafo. No entra: python-sync ni trackear documentos por símbolo.

## Implementation Path

_Outline the expected implementation route or affected surface._

src/sldb/selfdoc/python_scanner.py, src/sldb/code/py_module.py, src/sldb/code/imports.py, src/sldb/cli/commands/selfdoc_python.py

## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/selfdoc/test_import_context.py

## Done When

_Name the observable condition that makes the task complete._

Un test con un paquete con __init__ que reexporta, un import dentro de una función y un repo hermano produce el grafo esperado sin crear documentos en el store.
