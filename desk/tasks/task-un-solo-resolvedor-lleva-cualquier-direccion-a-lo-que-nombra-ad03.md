---
sldb:
  by: agent
  at: '2026-12-16T13:31:50Z'
  authority: generated
  via: create_document
id: task-un-solo-resolvedor-lleva-cualquier-direccion-a-lo-que-nombra-ad03
status: draft
summary: ''
tags: []
current_node: ritual-execution
history: []
references: []
depends_on:
- task-una-direccion-se-parsea-se-imprime-en-forma-canonica-y-las-escrituras-viejas-se-normalizan-a-ella-ad
pills: []
files: []
pointers: []
task_type: task.code
inherits_from: []
inherit_acceptance_context: false
atoms: []
from_drawer: desk/drawer/plans/direccion-unica-estructural-y-semantica/dag.yaml
---

# Un solo resolvedor lleva cualquier dirección a lo que nombra (AD03)

## Rationale

_Explain why this task exists or the business driver behind it._

Plan direccion-unica-estructural-y-semantica, nodo AD03 (JP 2026-12-16).

## Goal

_Describe the concrete result this task must produce._

sldb.api.resolve_address(store, address) devuelve lo que nombra una dirección estructural (store, modelo, documento, campo, sección, campo de modelo) o semántica (tag y sus documentos), leyendo el índice; las cuatro escrituras viejas entran por la normalización de AD02.

## Scope

_State what is in scope and what is out of scope._

Resolvedor nuevo y su exportación en sldb.api; los resolvedores existentes no se reemplazan todavía (eso es AD07/AD08). Fuera: cambiar los ids del grafo (AD04).

## Implementation Path

_Outline the expected implementation route or affected surface._

Sobre el índice (documents, records) y el DAG semántico; una dirección que no existe da un error tipado que la nombra; un comodín o familia devuelve la lista.

## Validation

_List the checks required before this task can close._

- test/components/sldb/store/test_address_resolve.py
- test/components/sldb/api/test_api_surface_contract.py

## Done When

_Name the observable condition that makes the task complete._

Cada forma de la gramática resuelve en un store sintético, incluidas una sección, un campo de modelo y un tag con descendientes.
