---
sldb:
  by: agent
  at: '2026-12-11T23:00:28Z'
  authority: generated
  via: create_document
id: task-sldb-stores-init-instala-un-hook-que-rechaza-la-edicion-a-mano-de-archivos-que-trackea-el-store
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
atoms:
- atom-decisiones-de-jp-del-2026-12-11-sobre-seis-tareas-de-decision-de-sldb
---

# sldb stores init instala un hook que rechaza la edición a mano de archivos que trackea el store

## Rationale

_Explain why this task exists or the business driver behind it._

JP decidió el 2026-12-11 que el bloqueo vive en sldb: los agentes editan con Write o Edit archivos que solo deben cambiar por la CLI, y nada lo impide.

## Goal

_Describe the concrete result this task must produce._

sldb stores init instala un hook (git pre-commit) que rechaza un commit cuando un archivo trackeado por el store cambió sin pasar por la API de sldb, con un mensaje que nombra el comando correcto.

## Scope

_State what is in scope and what is out of scope._

Entra: instalar y reinstalar el hook desde stores init, el chequeo de cambio fuera de la API y su mensaje. No entra: hooks de editores o de Claude Code.

## Implementation Path

_Outline the expected implementation route or affected surface._

src/sldb/api/stores/init_store.py, src/sldb/cli/commands/store_init.py

## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/store/test_store_init_hook.py

## Done When

_Name the observable condition that makes the task complete._

En un store sintético, editar a mano un documento trackeado y commitear falla con el mensaje; el mismo cambio hecho con la CLI de sldb pasa.
