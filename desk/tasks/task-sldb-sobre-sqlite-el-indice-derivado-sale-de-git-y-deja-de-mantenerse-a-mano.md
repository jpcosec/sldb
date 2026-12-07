---
sldb:
  by: agent
  at: '2026-12-07T10:47:25Z'
  authority: generated
  via: create_document
id: task-sldb-sobre-sqlite-el-indice-derivado-sale-de-git-y-deja-de-mantenerse-a-mano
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

# sldb sobre SQLite: el indice derivado sale de git y deja de mantenerse a mano

## Rationale

_Explain why this task exists or the business driver behind it._

JP 2026-12-07: sldb es lento y manual por dos causas: (1) el hasheo no aprovecha la localidad del arbol de Merkle ni la jerarquia dentro de cada documento (store_hash plano reescrito en cada operacion); (2) no hay base de datos real: .sldb/core guarda en YAML una copia de cada documento, los modelos y store_index.yaml, que se reescriben y se bajan a disco archivo por archivo, chocan entre sesiones y se llenaron de basura. Decision de JP: usar SQLite (stdlib, transacciones reales). Esto revierte la decision del 2026-11-04 de versionar .sldb/core.

## Goal

_Describe the concrete result this task must produce._

El indice de sldb vive en un SQLite derivado y no versionado, detras del puerto de almacenamiento de sldb; los .md siguen siendo la verdad. Una operacion sobre un documento es una sola transaccion y rehashea solo el camino de ese documento (documento -> secciones) hasta la raiz. .sldb/core sale de git en sldb y en los desks.

## Scope

_State what is in scope and what is out of scope._

Dentro: puerto de almacenamiento con implementacion SQLite; hashes de Merkle por documento y por seccion con actualizacion local; reconstruccion del SQLite desde los .md; retirar .sldb/core de git (y su regla en deskops); medir antes y despues. Fuera: cambiar el modelo de documentos o la API publica de sldb; kimun (E3 reemplazara este puerto).

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- 

## Done When

_Name the observable condition that makes the task complete._

Suite de sldb y tools/check.sh en verde; en un desk sintetico generado con la libreria deskops (kimun scripts/deskops_synthetic_desk.py) se miden add task, closeout, desk update y Board antes y despues, con los numeros en el cierre; editar un .md a mano ya no requiere desk update --apply; ningun archivo de .sldb/core versionado.
