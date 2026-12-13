---
sldb:
  by: agent
  at: '2026-12-13T04:00:08Z'
  authority: generated
  via: save_document_payload
# unclear | suggestion | alert
kind: unclear
# e.g., other_repo
sender_project: graph_ui
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-12-13T00:47:35'
# open | closed
status: closed
# project identity that acknowledged the note
acknowledged_by: sldb
# ISO 8601 timestamp, set when acknowledged
acknowledged_at: '2026-12-13T01:00:01'
# why the note was acknowledged; empty when no reason was given
ack_reason: Pasa a tarea y se resuelve en el mismo turno
# conversation thread/message the note came from, e.g. #hilo/1234
---

# apply_batch con expected_source_hash no casa con la revisión de bytes que ve un consumidor, y faltan nombres en sldb.api

_Describe the incoming message with enough evidence to triage._

graph_ui 626ef69 agregó la edición de campos y relaciones del workspace con control de concurrencia sobre sldb.api.apply_batch. Dos huecos: (1) expected_source_hash se compara contra el source_hash del shard, que en documentos escritos por deskops no coincide con la revisión que el consumidor obtiene de los bytes del archivo (doc_version); usarlo daba 409 en toda edición. graph_ui tuvo que contrastar la revisión contra los bytes recién leídos y pasar como guarda el payload vigente. Pedido: que apply_batch acepte como guarda la misma revisión que expone la lectura (doc_version o un campo de revisión de indexed_payload), o que las dos coincidan. (2) Al resolver por nombre pelado, apply_batch toma homónimos de otro modelo (PillDoc y TaskDoc con el mismo name); graph_ui usa id Model/name, pero conviene que el default no sea ambiguo o lo rechace. Además, graph_ui importa fuera de sldb.api: SLDBStoreError y SLDBValidationError (sldb.core.exceptions; ConflictError sí está en sldb.api), RelationDoc (sldb.models.relation_doc) y doc_version (sldb.api.documents.document_serialization). Pedido: reexportarlos en sldb.api.
