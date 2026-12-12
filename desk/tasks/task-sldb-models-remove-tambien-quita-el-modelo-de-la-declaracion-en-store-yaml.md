---
sldb:
  by: agent
  at: '2026-12-12T18:51:19Z'
  authority: generated
  via: create_document
id: task-sldb-models-remove-tambien-quita-el-modelo-de-la-declaracion-en-store-yaml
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

# sldb models remove también quita el modelo de la declaración en store.yaml

## Rationale

_Explain why this task exists or the business driver behind it._

Para borrar la SpecDoc local de docs/models.py (rama ember/local-specdoc) hay que sacar su entrada de .sldb/store.yaml, y no hay comando que lo haga: sldb models remove solo la saca del índice (que no se versiona) y stores declare --write reescribe la declaración entera desde el índice (67 líneas distintas en el store de sldb). Sin eso, quitar un modelo exige editar store.yaml a mano.

## Goal

_Describe the concrete result this task must produce._

sldb models remove NAME (y la API remove_model) quita también la entrada del modelo en la declaración de store.yaml, sin tocar el resto del archivo; con --keep-declared conserva el comportamiento actual.

## Scope

_State what is in scope and what is out of scope._

Entra: la API, el CLI, el test y la taxonomía si cambia. No entra: el merge driver ni stores declare.

## Implementation Path

_Outline the expected implementation route or affected surface._

src/sldb/api/model_registry, src/sldb/api/stores/store_declaration.py

## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/api/test_api_stores.py tests/store/test_stores_build.py tests/test_command_taxonomy.py

## Done When

_Name the observable condition that makes the task complete._

Test sintético: un store con dos modelos declarados; models remove de uno deja store.yaml con el otro intacto y sin el removido (diff de solo esas líneas). Falla sin el cambio.
