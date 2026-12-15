---
sldb:
  by: agent
  at: '2026-12-15T13:01:00Z'
  authority: generated
  via: create_document
id: task-la-raiz-sldb-deja-de-reexportar-sldb-no-usa-from-sldb-import-y-python-m-sldb-vive-en-una-base-para-b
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

# La raíz sldb deja de reexportar: sldb no usa from sldb import y python -m sldb vive en una base, para borrar src/sldb

## Rationale

_Explain why this task exists or the business driver behind it._

Not provided.

## Goal

_Describe the concrete result this task must produce._

Lo que falta del done-when de la migración a Polylith: no queda src/sldb. Hoy src/sldb/__init__.py existe solo para los reexportes perezosos de la raíz (from sldb import StructuredNLDoc) y para python -m sldb, y obliga al parche pkgutil.extend_path. Paso 1 (esta tarea): los 228 usos internos de from sldb import X pasan al módulo dueño o a sldb.api; __main__.py pasa a bases/sldb/cli (o la base que corresponda) y python -m sldb sigue funcionando; un test prohíbe from sldb import en components/, bases/ y test/. Paso 2 (cuando deskops, specIR y graph_ui cambien sus 18 from sldb import StructuredNLDoc por from sldb.api import StructuredNLDoc): borrar src/sldb y el parche.

## Scope

_State what is in scope and what is out of scope._

components/, bases/, test/, src/sldb/__main__.py, pyproject, docs/architecture/polylith-piloto.md.

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- python -m pytest -q -n 4 test && python -m sldb --help && poly check

## Done When

_Name the observable condition that makes the task complete._

Ningún archivo de components, bases o test hace from sldb import; python -m sldb --help funciona desde la base; la suite entera da los mismos fallos
