---
sldb:
  by: agent
  at: '2026-12-15T14:29:49Z'
  authority: generated
  via: create_document
id: task-las-caches-de-proceso-de-sldb-se-registran-se-pueden-vaciar-desde-sldb-api-y-tienen-limite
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

# Las cachés de proceso de sldb se registran, se pueden vaciar desde sldb.api y tienen límite

## Rationale

_Explain why this task exists or the business driver behind it._

Not provided.

## Goal

_Describe the concrete result this task must produce._

Nota 20261215-112903-suggestion-las-cach-s-de-proceso-de-sldb-crecen-sin-l-mite-una-funci-n-en-sldb-api-para-vaciarlas-o-lru (deskops): unas 38 cachés globales de proceso indexadas por ruta de store, sin límite ni función que las vacíe; un archivo de tests de deskops llega a 1,4 GB y dos baterías -n 4 agotaron 15 GB. Un residente o el servidor de graph_ui con varios desks crece igual. Hacer: un registro único de cachés de proceso (cada caché se declara al crearse), sldb.api.forget_process_caches(store=None) que vacía todas o las de un store, un test de contrato que falle si aparece una caché global nueva sin registrar (buscar con ast dicts/lru_cache a nivel de módulo), y un límite LRU por store donde la caché guarda contenido grande. Medir con un corpus sintético el pico antes y después de abrir N stores.

## Scope

_State what is in scope and what is out of scope._

Las cachés de components/ y bases/, un módulo de registro, la fachada sldb.api, command-taxonomy.md, tests.

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- python -m pytest -q test/components test/project/test_command_taxonomy.py test/project/test_clean_code_rules.py

## Done When

_Name the observable condition that makes the task complete._

forget_process_caches vacía todas las cachés registradas (test); el test de contrato encuentra cero cachés sin registrar; abrir N stores sintéticos no hace crecer la memoria sin límite (test con N y 4N)
