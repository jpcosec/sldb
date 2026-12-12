---
sldb:
  by: agent
  at: '2026-12-12T21:26:10Z'
  authority: generated
  via: create_document
id: task-sldb-api-anchors-expone-los-anclajes-que-cubren-un-documento-desde-el-indice-el-estado-de-un-anclaje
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

# sldb.api.anchors expone los anclajes que cubren un documento desde el índice, el estado de un anclaje con la fuente leída por quien llama y el alcance de un tag

## Rationale

_Explain why this task exists or the business driver behind it._

Nota 20261212-182537-suggestion-api-p-blica-para-leer-los-anclajes-de-un-documento-sin-cargar-el-runtime-ni-abrir-documentos-protegidos de graph_ui: el inspector del workspace necesita los CodeAnchorDoc que cubren un documento y su estado, pero check_anchors y anchors_resolve cargan todo el runtime y abren documentos antes de las guardias del workspace; el ember de graph_ui (rama ember/inspect-anchors) tuvo que usar sldb.store.* y submódulos internos, que graph_ui prohíbe.

## Goal

_Describe the concrete result this task must produce._

En sldb.api.anchors, públicos: (1) los anclajes que cubren un documento, directo o por tag en el DAG semántico, leídos del índice sin abrir cuerpos; (2) el estado de un anclaje dado su payload y el texto de la fuente que ya leyó quien llama (check_one público); (3) los tags de un payload y el alcance de un tag en el DAG (payload_tags, tag_reach) y parse_code_ref.

## Scope

_State what is in scope and what is out of scope._

Entra: reexportar o envolver lo que hoy es interno, sin leer archivos en (1) y (2); test sintético que prueba que (1) no abre ningún archivo de documento; taxonomía. No entra: cambiar graph_ui.

## Implementation Path

_Outline the expected implementation route or affected surface._

src/sldb/api/anchors/

## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/anchors tests/test_command_taxonomy.py

## Done When

_Name the observable condition that makes the task complete._

Test: anchors_covering(store, doc) devuelve los anclajes directos y por tag con un open() parcheado que falla si se lee un .md. Test: anchor_status(payload, source_text) da intacto/cambiado/perdido sin leer disco. Los nombres están en sldb.api.anchors y en la taxonomía.
