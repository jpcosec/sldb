---
sldb:
  by: agent
  at: '2026-12-15T05:32:45Z'
  authority: generated
  via: create_document
id: task-sldb-api-suma-lo-que-deskops-importa-de-internos-render-payload-errores-relationtypedoc-compose-docu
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

# sldb.api suma lo que deskops importa de internos: render_payload, errores, RelationTypeDoc, compose_document, index_generation, model_contract_changed, document_contract_hash, save_graph_snapshot y el cliente del residente

## Rationale

_Explain why this task exists or the business driver behind it._

Not provided.

## Goal

_Describe the concrete result this task must produce._

Nota 20261215-023031-unclear-deskops-necesita-estas-piezas-en-sldb-api-para-dejar-de-importar-internos (tarea B de deskops). Decidido (JP delegó): ya existen en sldb.api extract_payload (=extract_model_data), render_model_with_roundtrip (render+validar), registered_models (=load_store_index().models) y read_store. Se agregan: render_payload(model, payload) (=render_model_markdown, simétrico a extract_payload); SLDBError y SLDBRuleViolationError; RelationTypeDoc; compose_document(path, store); model_semantic_tags(model) (=flatten_model_semantics); store_project_root(store) (=project_root); index_generation(store) -> int (reemplaza index_db.is_built/generation; prepara el índice si falta); model_contract_changed(store, model_type) -> bool (reemplaza load_models_index().contract_hash vs hash_model_contract); document_contract_hash(model_type, markdown) (reemplaza hash_fields_with_map + contract_hash); save_graph_snapshot(snapshot_path) (reemplaza save_graph sobre un snapshot); split_markdown_nodes(text) (reemplaza AST_Handler().split_nodes). El cliente del residente (client.forward) baja de la base resident a un componente, para que sldb.api pueda exponerlo como forward_to_resident sin que un componente dependa de una base (regla Polylith). No se exponen: load_documents_index/load_models_index del layout viejo (los usa la migración legacy de deskops desk.py, que debe pasar a stores build) ni option_value (es leer argv, lo hace deskops). Cada símbolo nuevo con su fila en command-taxonomy.md y un test.

## Scope

_State what is in scope and what is out of scope._

sldb.api y los componentes que reexporta; el cliente del residente a un componente; command-taxonomy.md; tests. Se implementa después de integrar la migración a Polylith (tarea abierta), sobre su estructura.

## Implementation Path

_Outline the expected implementation route or affected surface._



## Validation

_List the checks required before this task can close._

- python -m pytest -q test/components/sldb/api test/projects 2>/dev/null || python -m pytest -q tests/api tests/test_command_taxonomy.py

## Done When

_Name the observable condition that makes the task complete._

Cada nombre listado se importa de sldb.api y hace lo mismo que el interno que reemplaza; ningún componente importa la base resident
