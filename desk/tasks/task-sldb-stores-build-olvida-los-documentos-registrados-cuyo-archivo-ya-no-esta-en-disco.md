---
sldb:
  by: agent
  at: '2026-12-15T20:01:54Z'
  authority: generated
  via: create_document
id: task-sldb-stores-build-olvida-los-documentos-registrados-cuyo-archivo-ya-no-esta-en-disco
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

# sldb stores build olvida los documentos registrados cuyo archivo ya no está en disco

## Rationale

_Explain why this task exists or the business driver behind it._

Not provided.

## Goal

_Describe the concrete result this task must produce._

Pedido de deskops desde ftcourier (inbox de deskops 20261215-163114): un closeout en otro checkout borra desk/reviews/<tarea>/*; en robocop2, tras git pull y sldb stores build, deskops doctor sigue diciendo 'Tracked document is gone' hasta que alguien corre deskops desk update --apply (pasó con FTC-60, FTC-61 y los lifecycle renombrados). El índice es derivado de los .md y la declaración: build debe dejarlo igual a lo que hay en disco. Hacer: stores build saca del índice (y de include.paths, como prune_missing_includes) todo documento registrado cuyo archivo no existe, y lo reporta en su salida; sin borrar nada de disco.

## Scope

_State what is in scope and what is out of scope._

El camino de sldb stores build (build_store), prune_missing_includes, tests con corpus sintético.

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- python -m pytest -q test/components/sldb/stores test/bases

## Done When

_Name the observable condition that makes the task complete._

Test: un documento registrado cuyo .md se borra fuera de sldb deja de estar en el índice y en include.paths tras stores build, y build lo nombra en su reporte; un build sin archivos faltantes no cambia nada
