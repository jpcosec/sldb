---
sldb:
  by: agent
  at: '2026-12-18T04:24:52Z'
  authority: generated
  via: create_document
# unclear | suggestion | alert
kind: suggestion
# e.g., other_repo
sender_project: specir
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-12-18T01:24:36'
# open: the note is deleted on ack, never closed
status: open
# project identity that acknowledged the note
# ISO 8601 timestamp, set when acknowledged
# why the note was acknowledged; empty when no reason was given
ack_reason: ''
# conversation thread/message the note came from, e.g. #hilo/1234
---

# doc_node_id rompe una dirección que ya es canónica (st/... → unresolved:doc/st/...)

_Describe the incoming message with enough evidence to triage._

sldb.api.doc_node_id no es idempotente: con una dirección que ya viene canónica la rompe.

  python -c "from sldb.api import doc_node_id as d; print(d('ViewDoc:x')); print(d('st/ViewDoc/x'))"
  st/ViewDoc/x
  unresolved:doc/st/ViewDoc/x

Lo vi en sldb main b61cf18fb, al pasar specIR a escribir con doc_node_id (AD10). En tests/visual/test_visual_projections.py:81, specIR tiene que darle Modelo:nombre porque la forma canónica sale como unresolved:doc/...

Pido que doc_node_id acepte cualquier forma que acepta normalize_address y devuelva la canónica: doc_node_id(x) == format_address(normalize_address(x)) para toda dirección de documento. Así quien escribe no tiene que saber en qué forma le llegó la referencia.
