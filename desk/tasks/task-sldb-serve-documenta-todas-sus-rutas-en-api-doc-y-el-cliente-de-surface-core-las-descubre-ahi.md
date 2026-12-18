---
sldb:
  by: agent
  at: '2026-12-18T06:30:41Z'
  authority: generated
  via: create_document
id: task-sldb-serve-documenta-todas-sus-rutas-en-api-doc-y-el-cliente-de-surface-core-las-descubre-ahi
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

# sldb serve documenta todas sus rutas en /api-doc y el cliente de surface-core las descubre ahí

## Rationale

_Explain why this task exists or the business driver behind it._

Pedido de graph_ui (nota del inbox del 2026-12-18): el editor de grafo debe hablar con sldb serve por su hydra:ApiDocumentation, no por rutas fijas.

## Goal

_Describe the concrete result this task must produce._

Cada ruta que despacha sldb serve vive en una tabla y aparece en GET /api-doc; createHttpClient de surface-core resuelve cada operación por el hydra:Link o TemplatedLink que lee de /api-doc.

## Scope

_State what is in scope and what is out of scope._

bases/sldb/cli/serve (routes.py, hydra_doc.py y las tablas de rutas) y surface/src/core/client.ts. Sin cambiar el contrato de ninguna ruta.

## Implementation Path

_Outline the expected implementation route or affected surface._

1) Pasar la cadena de ifs de routes.py a tablas (método, ruta o prefijo, descripción) que lean a la vez el despacho y hydra_doc. 2) Un test que compare las rutas despachadas con las documentadas. 3) createHttpClient pide /api-doc una vez y arma cada pedido desde su link; una operación no documentada falla con un error claro.

## Validation

_List the checks required before this task can close._

- PYTHONPATH=$PWD/components:$PWD/bases python -m pytest -q test -k 'hydra or api_doc'
- cd surface && npm test

## Done When

_Name the observable condition that makes the task complete._

GET /api-doc lista toda ruta despachada (lo prueba un test) y client.ts no tiene literales de ruta salvo /api-doc.
