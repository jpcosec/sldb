---
sldb:
  by: agent
  at: '2026-12-07T15:26:33Z'
  authority: generated
  via: create_document
id: task-proceso-residente-la-cli-de-deskops-y-sldb-le-habla-a-un-proceso-vivo-en-vez-de-arrancar-python-en-c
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

# Proceso residente: la CLI de deskops y sldb le habla a un proceso vivo en vez de arrancar Python en cada comando

## Rationale

_Explain why this task exists or the business driver behind it._

JP 2026-12-07: tras SQLite y quitar trabajo repetido (sldb 17e729e5c, deskops 32eb6950a), add task sigue en ~1 s y JP lo considera demasiado. Perfil: ~0,7 s es solo arrancar Python e importar deskops+sldb (deskops --help tarda 0,68 s sin hacer nada); el resto son reglas al escribir (indice de aristas compuesto dos veces) y 8 render del mismo documento. Mientras cada comando arranque un proceso nuevo, ninguna optimizacion baja de ~0,7 s.

## Goal

_Describe the concrete result this task must produce._

Un proceso residente por store (partiendo de lo que ya existe en sldb serve) mantiene cargados modelos, registro de comandos, indice SQLite y el indice de aristas compuesto en memoria; la CLI de deskops y sldb es un cliente delgado (sin importar sldb ni pydantic) que le reenvia el comando por un socket local en .sldb_cache y, si no hay residente, lo levanta o corre en proceso. Invalida lo que cambio por el barrido lstat que ya tiene el indice SQLite.

## Scope

_State what is in scope and what is out of scope._

Dentro: mecanismo generico en sldb (servidor residente + cliente delgado + ciclo de vida: arranque bajo demanda, apagado por inactividad, una instancia por store, lock); deskops lo usa para todos sus comandos; salidas identicas. Fuera: rediseno del indice de aristas incremental o reglas por vecindario (tarea aparte si hace falta despues); kimun (tiene su propia tarea).

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- 

## Done When

_Name the observable condition that makes the task complete._

En un desk sintetico chico (deskops init + 20 tareas en /dev/shm, nunca un desk real), con el residente tibio: deskops --help y add task bajan de 100 ms; list tasks y Board bajan de 100 ms; en frio no empeoran respecto de hoy. Tests puntuales del cliente, del ciclo de vida y de salidas identicas; sin suites completas para medir.
