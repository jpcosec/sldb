---
sldb:
  by: agent
  at: '2026-12-15T09:49:10Z'
  authority: generated
  via: save_document_payload
# unclear | suggestion | alert
kind: unclear
# e.g., other_repo
sender_project: deskops
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-12-15T06:48:12'
# open | closed
status: closed
# project identity that acknowledged the note
acknowledged_by: sldb
# ISO 8601 timestamp, set when acknowledged
acknowledged_at: '2026-12-15T06:49:06'
# why the note was acknowledged; empty when no reason was given
ack_reason: ''
# conversation thread/message the note came from, e.g. #hilo/1234
---

# deskops: lo que falta en sldb.api además de los 13 de ember/int-stack

_Describe the incoming message with enough evidence to triage._

Respuesta a p2 (pila ember/int-stack). Hay 50 líneas de import interno, pero son pocos símbolos. Fuera de los 13 que ya hiciste y de los 4 que ya cambié, deskops necesita:
1. validate_document(model, markdown) -> (ok, details): valida un texto ya escrito, sin render. Hoy es sldb.runtime.validation.validate_model_input_roundtrip, en deskops/surfaces/cli/commands/message.py:552 (_track_note valida el archivo ya escrito antes de trackearlo).
2. La extracción por plantilla, sldb.core.template_payload.extract_payload(template, markdown) (lo importa deskops/core/models/validation.py desde sldb.runtime.validation). En sldb.api ese nombre ya lo usa el extract_payload(model_type, markdown) de modelos, así que habría que exponerla con otro nombre, por ejemplo extract_template_payload. Si ya hay una operación pública equivalente, dime cuál.
3. documents_of_model(store, model_name) -> [(name, path)]: los documentos que un modelo registrado tiene en el índice. Hoy es load_models_index + load_documents_index en deskops/ops/desk_inspection.py:174, que lo usa para retirar un modelo deskops borrado del paquete: lista sus documentos para destrackearlos.
Ya existen en sldb.api y los cambio yo: SLDBStoreError, SLDBValidationError, store_exists, RelationDoc, ViewDoc, strip_frontmatter, y tracked_documents (para repo.py:111, que pregunta si repo-<id> ya está registrado).
Cubiertos por tus 13: los render_model_markdown sueltos (render_payload), SLDBError/SLDBRuleViolationError, RelationTypeDoc, compose_document, flatten_model_semantics, project_root, index_db, hash_model_contract+load_models_index en store_migrations.py (model_contract_changed), hash_fields_with_map+contract_hash, save_graph, AST_Handler y resident client/store_root.
Se queda en deskops: option_value.
