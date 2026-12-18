---
sldb:
  by: agent
  at: '2026-12-18T09:14:00Z'
  authority: generated
  via: create_document
id: task-selfdoc-python-sync-prune-lost-borra-los-documentos-de-simbolos-que-dejaron-el-codigo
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

# selfdoc python-sync --prune-lost borra los documentos de símbolos que dejaron el código

## Rationale

_Explain why this task exists or the business driver behind it._

El desk de sldb tiene 2561 PythonSymbolDoc marcados lost (módulos de antes de Polylith: sldb.api.corpus...). python-sync los conserva a propósito (lost es una alerta fuerte) pero no hay ninguna operación para borrarlos en bloque: stores check da 2561 alertas store/symbol-lost que nadie puede atender, y su fix nombra un comando que no existe ('python-sync' en vez de 'sldb selfdoc python-sync').

## Goal

_Describe the concrete result this task must produce._

sldb selfdoc python-sync --prune-lost borra (por la API de sldb, con su retiro registrado) los PythonSymbolDoc del sistema sincronizado que ya están marcados lost o que este sync marcaría lost; sin la opción, el comportamiento no cambia. El fix de store/symbol-lost nombra el comando real.

## Scope

_State what is in scope and what is out of scope._

bases/sldb/selfdoc (python_materialize, report, comando), bases/sldb/cli/commands/selfdoc.py, components/sldb/stores/store_check.py (texto del fix), docs y CHANGELOG.

## Implementation Path

_Outline the expected implementation route or affected surface._

1) Opción --prune-lost en python-sync que planifica borrados de los lost en lugar de marcarlos. 2) Borrar por la operación de borrado de documentos de sldb. 3) Reporte con 'pruned'. 4) Tests sintéticos: un símbolo que desaparece queda lost sin la opción y se borra con ella; un lost de otro system no se toca.

## Validation

_List the checks required before this task can close._

- PYTHONPATH=$PWD/components:$PWD/bases python -m pytest -q test -k 'selfdoc or symbol'

## Done When

_Name the observable condition that makes the task complete._

Los tests pasan y, en el desk de sldb, sldb selfdoc python-sync --prune-lost deja stores check sin store/symbol-lost.
