---
sldb:
  by: agent
  at: '2026-12-16T10:33:45Z'
  authority: generated
  via: create_document
id: task-una-seccion-de-viewdoc-declara-campos-calculados-prefijo-de-tag-y-expresion-del-lenguaje-de-reglas-y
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

# Una sección de ViewDoc declara campos calculados (prefijo de tag y expresión del lenguaje de reglas) y el orden de una lista

## Rationale

_Explain why this task exists or the business driver behind it._

deskops2 (R6) corre sus vistas con run_view y le quedan 562 líneas de Python que solo dan forma al resultado (nota de deskops2 20261216-072719); con los puntos 1 a 4 bajarían a unas 220. El punto 5 ya entró (ebac2ad6e: `version` por fila).

## Goal

Una sección declara campos calculados por fila sin código de consumidor (nota de deskops2 20261216-072719, puntos 2 y 4): el valor de un tag por prefijo (`owner:` → `ana`) y una expresión del lenguaje de reglas sobre el payload; y una lista del payload puede salir ordenada por un orden declarado en el ViewDoc.



## Scope

_State what is in scope and what is out of scope._

components/sldb/views y el modelo ViewDoc; reutilizar el evaluador del lenguaje de reglas (sldb.stores.rules) sin un lenguaje nuevo. El estado de una evidencia de cierre es de deskops: se expresa con estas dos piezas, no como caso especial.


## Implementation Path

_Outline the expected implementation route or affected surface._

Campo calculado = `{name, tag_prefix}` o `{name, expr}`; orden = `{field, order: [...]}` como `group_order`. Validado al escribir el ViewDoc (una expresión que no parsea se rechaza).


## Validation

_List the checks required before this task can close._

- test/components/sldb/views: tag por prefijo, expresión, lista ordenada; un ViewDoc con expresión inválida se rechaza al guardar; docs/architecture/views.md lo describe.

## Done When

_Name the observable condition that makes the task complete._

Las vistas de deskops2 que lo usan quitan ese Python de forma y deskops2 lo confirma por nota.
