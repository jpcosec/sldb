---
sldb:
  by: agent
  at: '2026-12-12T13:18:42Z'
  authority: generated
  via: create_document
id: task-un-vinculo-declarado-cuyo-destino-falta-no-rompe-apply-models-ni-bloquea-stores-add-y-stores-list-pa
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

# Un vínculo declarado cuyo destino falta no rompe apply_models ni bloquea stores add y stores list para repararlo

## Rationale

_Explain why this task exists or the business driver behind it._

Un store que declara un link a un store ausente hace fallar inherit_model con 'No store is linked' dentro de apply_models, y eso tumba también stores add y stores list, las órdenes que servirían para repararlo. specIR lo esquiva en su fixture (4d79fb0). Nota 20261212-101808-suggestion-un-v-nculo-declarado-que-falta-rompe-apply-models-y-bloquea-stores-add-list-c-rculo-vicioso. Es también la causa de la falla 'No store is linked as deskops' que aparece en los tests de sldb en cualquier worktree.

## Goal

_Describe the concrete result this task must produce._

Con un link roto, apply_models sigue con los modelos que sí resuelven y avisa del link faltante; stores add y stores list funcionan para repararlo.

## Scope

_State what is in scope and what is out of scope._

Entra: tolerar el link ausente en apply_models/inherit_model con un aviso nombrado, y que stores add/list no pasen por la ruta que falla. No entra: crear el store faltante.

## Implementation Path

_Outline the expected implementation route or affected surface._

src/sldb/store, src/sldb/api/stores

## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/store tests/api/test_api_stores.py

## Done When

_Name the observable condition that makes the task complete._

Test sintético: un store con un link declarado a una ruta que no existe; stores list lo muestra como faltante, stores add lo repara, y apply_models no levanta; falla sin el arreglo.
