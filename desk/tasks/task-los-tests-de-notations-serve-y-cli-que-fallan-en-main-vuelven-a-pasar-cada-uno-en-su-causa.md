---
sldb:
  by: agent
  at: '2026-12-14T23:26:14Z'
  authority: generated
  via: create_document
id: task-los-tests-de-notations-serve-y-cli-que-fallan-en-main-vuelven-a-pasar-cada-uno-en-su-causa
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
task_type: task.debug
inherits_from: []
inherit_acceptance_context: false
atoms: []
---

# Los tests de notations, serve y cli que fallan en main vuelven a pasar, cada uno en su causa

## Rationale

_Explain why this task exists or the business driver behind it._

Not provided.

## Goal

_Describe the concrete result this task must produce._

En sldb main (7393b444b), con un venv limpio con [code,mcp] y PYTHONPATH=src, tests/notations, tests/test_serve.py, tests/serve, tests/cli/test_cli_full_use.py, tests/store, tests/models y tests/api dan unas 10 fallas y 144 errores. Nadie los tiene asignados. Agruparlos por causa (fixture compartida, import, entorno, cambio de contrato), arreglar cada causa en el código o en la prueba según corresponda, sin borrar ni marcar skip/xfail pruebas para tapar.

## Scope

_State what is in scope and what is out of scope._

tests/ y lo de src/sldb que cada causa requiera.

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- python -m pytest -q -n 4 tests/notations tests/test_serve.py tests/serve tests/store tests/models tests/api tests/cli

## Done When

_Name the observable condition that makes the task complete._

Esos directorios pasan en un venv limpio con [code,mcp]; cada causa tiene su commit y su línea en el cierre
