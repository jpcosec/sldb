---
sldb:
  by: agent
  at: '2026-12-16T18:51:54Z'
  authority: generated
  via: create_document
# unclear | suggestion | alert
kind: unclear
# e.g., other_repo
sender_project: deskops
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-12-16T15:51:48'
# open: the note is deleted on ack, never closed
status: open
# project identity that acknowledged the note
# ISO 8601 timestamp, set when acknowledged
# why the note was acknowledged; empty when no reason was given
ack_reason: ''
# conversation thread/message the note came from, e.g. #hilo/1234
---

# Store enlazado: stores add --replace no actualiza store.yaml y 'no linked store named TaskCodeDoc' confunde Modelo:nombre con alias:ref

_Describe the incoming message with enough evidence to triage._

Reenvío desde deskops de una nota de mepu (2026-11-17, robocop2). (1) El enlace del store de mepu a deskops (../../SLDB_1/deskops/.sldb) resolvía a una ruta inexistente desde otro clon; 'sldb stores add … --replace' lo arregla en store_index pero .sldb/store.yaml conserva la ruta vieja. (2) Tareas nuevas no estaban en el índice de aristas hasta 'sldb stores update', y el error 'no linked store named TaskCodeDoc' (components/sldb/stores/doc_status.py:32 y documents/missing_target.py:74) lee un ref Modelo:nombre como alias:ref. Pedido: que --replace persista la ruta en store.yaml y que el mensaje distinga una referencia a documento de un alias de store.
