---
sldb:
  by: agent
  at: '2026-12-15T11:01:37Z'
  authority: generated
  via: create_document
id: task-sldb-anchors-check-usa-7-a-8-gb-de-memoria-y-corre-mas-de-una-hora-en-un-store-de-1-6-gb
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

# sldb anchors check usa 7 a 8 GB de memoria y corre más de una hora en un store de 1,6 GB

## Rationale

_Explain why this task exists or the business driver behind it._

Not provided.

## Goal

_Describe the concrete result this task must produce._

Medido en robocop2 el 2026-12-15: el lint-spec de antonia-lab corre sldb anchors check --store <su store> --format json; un proceso llegó a 8 GB de RSS en 1 h 33 min y otro a 7 GB en 33 min, y entre los dos llenaron el swap (15/15 GB) de la máquina. El store pesa 1,6 GB. Encontrar qué se acumula (probable: leer y retener cada documento o cada fuente de código entera, o el AST de todos los archivos a la vez) y hacer que anchors check corra en memoria acotada y en minutos: procesar anclaje por anclaje liberando lo leído, y no reconstruir ni rehashear lo que no cambió. Medir con un corpus sintético grande (no el store de antonia-lab) que reproduzca el crecimiento.

## Scope

_State what is in scope and what is out of scope._

El comando y la operación de anchors check (componente anchors y su base), un test de memoria acotada con corpus sintético.

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- python -m pytest -q test/components/sldb/anchors

## Done When

_Name the observable condition that makes the task complete._

Con un corpus sintético de varios miles de anclajes, el pico de memoria de anchors check no crece con el número de anclajes y el tiempo cae a lo medido en el .md
