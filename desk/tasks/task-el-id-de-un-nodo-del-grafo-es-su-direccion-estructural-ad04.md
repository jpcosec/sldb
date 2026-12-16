---
sldb:
  by: agent
  at: '2026-12-16T16:45:20Z'
  authority: generated
  via: create_document
id: task-el-id-de-un-nodo-del-grafo-es-su-direccion-estructural-ad04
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
from_drawer: desk/drawer/plans/direccion-unica-estructural-y-semantica/dag.yaml
---

# El id de un nodo del grafo es su direccion estructural (AD04)

## Rationale

_Explain why this task exists or the business driver behind it._

La gramatica de direcciones (AD01-AD03) ya existe; el grafo sigue nombrando nodos con sldb://, asi que una misma cosa tiene dos nombres.

## Goal

_Describe the concrete result this task must produce._

Los ids de nodo del indice de aristas y del grafo son direcciones canonicas (st/Modelo/doc, st/Modelo/@campo, st/Modelo/doc#seccion, se/tag); sldb:// solo se acepta como entrada.

## Scope

_State what is in scope and what is out of scope._

node_ids emite direcciones canonicas; EDGE_INDEX_VERSION sube y los shards se reconstruyen; federation.qualify_id usa el prefijo store: de la gramatica. Fuera: aristas a secciones o valores (AD06), modelos calificados (AD05), migrar consumidores (AD08).

## Implementation Path

_Outline the expected implementation route or affected surface._

components/sldb/store/edge_index (node_ids, federation), graph, api, mcp; goldens de graph/edges/where cambian solo en los ids.

## Validation

_List the checks required before this task can close._

- test/components/sldb/store/test_node_ids_are_addresses.py

## Done When

_Name the observable condition that makes the task complete._

Ningun shard reconstruido contiene sldb://; reconstruir desde cero da el mismo grafo salvo los ids; la suite completa pasa.
