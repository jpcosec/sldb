---
sldb:
  by: agent
  at: '2026-12-07T16:25:46Z'
  authority: generated
  via: create_document
id: task-indice-de-aristas-incremental-una-escritura-aplica-el-delta-de-sus-aristas-y-las-reglas-consultan-el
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

# Indice de aristas incremental: una escritura aplica el delta de sus aristas y las reglas consultan el grafo mantenido, sin recomponer

## Rationale

_Explain why this task exists or the business driver behind it._

JP 2026-12-07: con el residente (sldb aa4b9fd5a, deskops ed2799a0c) add task queda en ~330 ms y el Board tras una escritura en ~2,4 s porque cada escritura sube la generacion del store, invalida el memo del indice de aristas y check_on_write -> rule_graph -> load_edge_index -> compose_edge_index lo recompone entero (shards de todos los modelos y stores enlazados), dos veces por add task (tarea + Board). JP: kimun no es solo eso, asi que es bueno subir la vara aca.

## Goal

_Describe the concrete result this task must produce._

Las aristas viven en el indice SQLite por documento de origen; escribir un documento extrae solo sus aristas, calcula el delta contra lo guardado y lo aplica en la misma transaccion; la composicion se cachea por store con la generacion de cada uno (los enlazados no se invalidan por escrituras propias) y el residente mantiene el grafo en memoria aplicando el mismo delta; las reglas al escribir consultan ese grafo; add task hace una sola transaccion (tarea + Board) y corre las reglas una vez.

## Scope

_State what is in scope and what is out of scope._

Dentro: tabla de aristas por origen y su delta; cache de composicion por store; grafo en memoria del residente; rule_graph sobre el grafo mantenido; una transaccion para add task en deskops; reconstruccion completa solo en build/rebuild. Opcional y medido: evaluar solo las reglas que tocan el vecindario del documento cambiado. Fuera: cambiar la semantica de las reglas o el lenguaje de reglas.

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- 

## Done When

_Name the observable condition that makes the task complete._

Las reglas ven exactamente el mismo grafo que antes: test que compara el grafo incremental contra uno recompuesto desde cero tras una secuencia de create/update/delete/move sobre un desk sintetico, incluidos stores enlazados. En desk sintetico chico (deskops init + 20 tareas en /dev/shm, nunca un desk real) con residente tibio: add task < 100 ms y Board justo despues de una escritura < 150 ms. Tests puntuales; sin suites completas para medir.
