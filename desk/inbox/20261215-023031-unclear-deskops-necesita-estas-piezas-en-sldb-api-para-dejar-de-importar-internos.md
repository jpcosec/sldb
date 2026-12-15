---
sldb:
  by: agent
  at: '2026-12-15T05:32:55Z'
  authority: generated
  via: save_document_payload
# unclear | suggestion | alert
kind: unclear
# e.g., other_repo
sender_project: deskops
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-12-15T02:30:31'
# open | closed
status: closed
# project identity that acknowledged the note
acknowledged_by: sldb
# ISO 8601 timestamp, set when acknowledged
acknowledged_at: '2026-12-15T02:32:51'
# why the note was acknowledged; empty when no reason was given
ack_reason: ''
# conversation thread/message the note came from, e.g. #hilo/1234
---

# deskops necesita estas piezas en sldb.api para dejar de importar internos

_Describe the incoming message with enough evidence to triage._

deskops va a importar solo de sldb.api (tarea B del desk de deskops; un test de arquitectura lo va a exigir). Hoy importa 29 veces módulos internos. Ya están en sldb.api: store_exists, SLDBStoreError, SLDBValidationError, RelationDoc, ViewDoc, strip_frontmatter. FALTAN (símbolo — módulo interno actual — usos en deskops):
- extract_model_data, render_model_markdown, validate_model_input_roundtrip, extract_payload — sldb.runtime.validation — 17
- project_root, store_root, option_value — sldb.store.layout / sldb.resident.roots — 7
- load_store_index, load_documents_index, load_models_index, index_db — sldb.store.io — 9
- SLDBError, SLDBRuleViolationError — sldb.core.exceptions — 3
- RelationTypeDoc — sldb.models.relation_type_doc — 2
- flatten_model_semantics — sldb.store.semantic_tags — 2
- hash_model_contract, hash_fields_with_map — sldb.store.hashing — 2
- contract_hash — sldb.store.graph.language.contract_hash — 1
- save_graph — sldb.store.graph.graph_io — 1
- compose_document — sldb.links — 1
- client — sldb.resident — 1
- AST_Handler — sldb.core.ast — 1
Pedido: decidir cuáles exponer tal cual en sldb.api y cuáles tienen ya una operación pública equivalente (respóndelo y deskops cambia el import). Para los índices (load_*_index, index_db) probablemente conviene una operación de lectura del store en vez de los loaders crudos. deskops no construye workarounds mientras tanto.
