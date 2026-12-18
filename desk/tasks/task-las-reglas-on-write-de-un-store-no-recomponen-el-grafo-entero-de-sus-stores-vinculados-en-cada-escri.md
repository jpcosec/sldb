---
sldb:
  by: agent
  at: '2026-12-18T14:22:57Z'
  authority: generated
  via: create_document
id: task-las-reglas-on-write-de-un-store-no-recomponen-el-grafo-entero-de-sus-stores-vinculados-en-cada-escri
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
closeout_evidence:
- tests
- commit
---

# Las reglas on_write de un store no recomponen el grafo entero de sus stores vinculados en cada escritura

## Rationale

_Explain why this task exists or the business driver behind it._

Un `deskops edit task` en el desk de deskops tarda ~20 s (perfilado: 91 s, 65 s en check_on_write → rule_graph → compose_edge_index). La capa del store vinculado sldb, que ahora tiene ~6500 símbolos, se lee entera en cada proceso nuevo: 11 447 partes, cada una calificada (qualify/qualify_id 755 mil veces, 28 s) y estampada. El costo de escribir en un store crece con el tamaño de lo que enlaza.

## Goal

_Describe the concrete result this task must produce._

Escribir un documento en un store con vínculos grandes cuesta lo que cuesta su propio store: las reglas on_write leen de los vinculados solo lo que sus consultas tocan, o una composición calificada que persiste entre procesos.

## Scope

_State what is in scope and what is out of scope._

components/sldb/stores/rules (rule_graph, rules_on_write) y components/sldb/store/edge_index (federation.qualify, store_layer); sin cambiar qué reglas se evalúan ni sus hallazgos.

## Implementation Path

_Outline the expected implementation route or affected surface._

1) Medir con un store sintético que enlaza otro de 5000 documentos: tiempo de una escritura. 2) Elegir: (a) componer los vinculados solo si alguna regla on_write del store los consulta, (b) persistir la capa calificada por generación del vinculado, o (c) calificar en lote sin pasar por kind() por id. 3) Test de rendimiento sintético.

## Validation

_List the checks required before this task can close._

- PYTHONPATH=$PWD/components:$PWD/bases python -m pytest -q test -k 'rules or edge_index'

## Done When

_Name the observable condition that makes the task complete._

Una escritura en un store que enlaza 5000 documentos no tarda más del doble que sin el vínculo, con los tests de reglas verdes.
