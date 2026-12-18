---
sldb:
  by: agent
  at: '2026-12-18T11:50:34Z'
  authority: generated
  via: create_document
id: task-python-sync-escribe-miles-de-simbolos-sin-replanificar-ni-reextraer-cada-uno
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
closeout_evidence:
- tests
- commit
---

# python-sync escribe miles de símbolos sin replanificar ni reextraer cada uno

## Rationale

_Explain why this task exists or the business driver behind it._

Sincronizar los ~6500 símbolos de sldb tarda más de 10 min (perfil de 200 símbolos: 12 s, ~60 ms cada uno). plan_python_documents corre dos veces (antes de escribir y otra vez para el reporte: 35% del tiempo) y track_document_file valida y extrae cada documento al entrar (~15 ms). Una corrida tan larga en el desk real coincidió con escritores de deskops bloqueados (no reproducido en stores sintéticos).

## Goal

_Describe the concrete result this task must produce._

Un python-sync de miles de símbolos en el desk de sldb termina en pocos minutos: el reporte final sale de lo escrito sin replanificar, y la validación de entrada no reextrae lo que el plan ya validó.

## Scope

_State what is in scope and what is out of scope._

bases/sldb/cli/commands/selfdoc.py, selfdoc_write*.py, bases/sldb/selfdoc/python_materialize.py; sin cambiar los documentos generados.

## Implementation Path

_Outline the expected implementation route or affected surface._

1) _write_python arma el reporte final desde los planes y lo escrito, sin un segundo plan_python_documents. 2) Pasar el payload ya validado del plan a track_document_file para no extraer de nuevo. 3) Medir con un store sintético de 2000 símbolos antes y después.

## Validation

_List the checks required before this task can close._

- PYTHONPATH=$PWD/components:$PWD/bases python -m pytest -q test -k selfdoc

## Done When

_Name the observable condition that makes the task complete._

Un test de rendimiento sintético (2000 símbolos) baja al menos a la mitad y los tests de selfdoc siguen verdes.
