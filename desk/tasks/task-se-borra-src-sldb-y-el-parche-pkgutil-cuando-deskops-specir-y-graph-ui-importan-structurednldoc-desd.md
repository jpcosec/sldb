---
sldb:
  by: agent
  at: '2026-12-15T14:13:29Z'
  authority: generated
  via: create_document
id: task-se-borra-src-sldb-y-el-parche-pkgutil-cuando-deskops-specir-y-graph-ui-importan-structurednldoc-desd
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

# Se borra src/sldb y el parche pkgutil cuando deskops, specIR y graph_ui importan StructuredNLDoc desde sldb.api

## Rationale

_Explain why this task exists or the business driver behind it._

Not provided.

## Goal

_Describe the concrete result this task must produce._

Paso 2 de sacar la raíz (paso 1 en f42382aaf: nada interno de sldb importa desde la raíz). Quedan los from sldb import StructuredNLDoc de deskops, specIR y graph_ui; se les pidió el 2026-12-15 cambiarlos a from sldb.api import StructuredNLDoc. Cuando no quede ninguno: borrar src/sldb/__init__.py y el extend_path; python -m sldb, el editable y el wheel siguen funcionando.

## Scope

_State what is in scope and what is out of scope._

src/sldb, pyproject, docs/architecture/polylith-piloto.md.

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- python -m pytest -q -n 3 test && python -m sldb --help && poly check

## Done When

_Name the observable condition that makes the task complete._

No existe src/sldb; el editable y el wheel instalan; python -m sldb --help funciona; deskops, specIR y graph_ui importan contra ese sldb
