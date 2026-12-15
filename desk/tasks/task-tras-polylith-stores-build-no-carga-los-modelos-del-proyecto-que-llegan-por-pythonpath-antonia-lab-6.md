---
sldb:
  by: agent
  at: '2026-12-15T20:57:56Z'
  authority: generated
  via: create_document
id: task-tras-polylith-stores-build-no-carga-los-modelos-del-proyecto-que-llegan-por-pythonpath-antonia-lab-6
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

# Tras Polylith, stores build no carga los modelos del proyecto que llegan por --pythonpath (antonia-lab: 68 de 547 documentos)

## Rationale

_Explain why this task exists or the business driver behind it._

Not provided.

## Goal

_Describe the concrete result this task must produce._

Alerta de antonia-lab (inbox-note-sldb-polylith-stores-build-pierde-los-modelos-del-proyecto-antonia-lab-68-de-547-documentos): desde el 15-12, en un store cuyos modelos tienen model_ref del propio proyecto (p. ej. modelos:Termino, cargados con --pythonpath wiki-spec/_construccion), sldb stores build/update deja 68 documentos en 9 modelos; con c24ab8749 (antes de Polylith) el mismo store da 547 en 23 modelos. sldb models show Termino --pythonpath ... responde 'Unknown model target: models/Termino'. Reproducir con un store sintético en /dev/shm con un modelo propio en una carpeta pasada por --pythonpath (y también por PYTHONPATH), comparar c24ab8749 contra main, encontrar el commit que lo rompió (git bisect si hace falta; sospechosos: el borrado de src/sldb y el paquete namespace, o legacy_paths) y arreglarlo. Lo de 'from sldb import' y el venv viejo con 'cannot import name main from sldb.cli' no se arreglan: se contestan (usar sldb.api; reinstalar el venv).

## Scope

_State what is in scope and what is out of scope._

Carga de model_ref del proyecto y --pythonpath en el CLI y en sldb.api; tests con store sintético.

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- python -m pytest -q test/components/sldb/stores test/bases

## Done When

_Name the observable condition that makes the task complete._

Test que falla en main y pasa con el arreglo: un store sintético con un modelo propio cargado por --pythonpath trackea todos sus documentos con stores build y models show lo encuentra
