---
sldb:
  by: agent
  at: '2026-11-30T17:28:28Z'
  authority: generated
  via: create_document
id: task-ligar-a-clases-las-funciones-de-store-path-que-los-consumidores-importan-sin-nombre-publico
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

# Ligar a clases las funciones de store_path que los consumidores importan sin nombre público

## Rationale

_Explain why this task exists or the business driver behind it._

JP, 2026-11-30: las funciones que deskops, IR y graph_ui importan desde rutas internas de sldb (deuda de superficie sin-nombre-publico, 60 símbolos) deberían estar ligadas a sus clases y no declararse una por una. La medición (tools/governability.py, D1, y el primer parámetro de cada una) muestra que 13 reciben store_path y casi siempre el par (store_path, root), con root = project_root(store_path).

## Goal

_Describe the concrete result this task must produce._

Las 13 funciones de store_path quedan como métodos de una clase por módulo (eje de contracts/layers.toml): grafo en StoreLocation (at, semantic_index_path, edges_shards_dir, load_semantic_index, indexed_documents); admin_del_store en DeclaredStore(StoreLocation) (declaration_path, load_declaration, save_declaration, declare, tracked_rows, apply_includes); las tres de un solo uso en su módulo (has_rules, install_merge_driver, federated_stores) se exportan por sldb.api. Los consumidores las usan desde sldb.api.

## Scope

_State what is in scope and what is out of scope._

Dentro: src/sldb/api/stores, src/sldb/api/__init__.py, y los imports de deskops y graph_ui (código y tests). Fuera: contracts/ y tools/check_* (de w6G:p1); los grupos de graph y model_type (otra tarea); mover los cuerpos de las funciones internas del store a métodos (fase siguiente, medida por D1).

## Implementation Path

_Outline the expected implementation route or affected surface._

Una clase por eje para no romper los anillos: StoreLocation es del eje grafo (k1) y no puede importar de las librerías; DeclaredStore va en api/stores/apply_declaration.py (admin_del_store) para no crear un archivo sin eje. Sin capa de compatibilidad: los consumidores cambian en el mismo trabajo.

## Validation

_List the checks required before this task can close._

- python -m pytest -q tests/test_store_object_methods.py
- bash tools/check.sh --fast
- python tools/check_surface.py

## Done When

_Name the observable condition that makes the task complete._

check_surface ya no cuenta esas 13 entre los símbolos sin puerta; los tests tocados de sldb, deskops y graph_ui pasan; bash tools/check.sh --fast pasa.
