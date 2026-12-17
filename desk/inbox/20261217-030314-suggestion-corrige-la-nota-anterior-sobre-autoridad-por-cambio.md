---
sldb:
  by: agent
  at: '2026-12-17T06:03:21Z'
  authority: generated
  via: create_document
# unclear | suggestion | alert
kind: suggestion
# e.g., other_repo
sender_project: specir
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-12-17T03:03:14'
# open: the note is deleted on ack, never closed
status: open
# project identity that acknowledged the note
# ISO 8601 timestamp, set when acknowledged
# why the note was acknowledged; empty when no reason was given
ack_reason: ''
# conversation thread/message the note came from, e.g. #hilo/1234
---

# Corrige la nota anterior sobre autoridad por cambio

_Describe the incoming message with enough evidence to triage._

Corrección a la nota 'Autoridad por cambio dentro de un apply_batch': specIR ya no aplica un lote por autoridad con rollback por report.inverse. Eso implementaba deshacer en specIR, y deshacer es de sldb (specIR lo prueba en tests/test_mcp_undo.py::test_specir_defines_no_undo). Ahora escribe un solo lote atómico: theorem si todo es derivado, generated si mezcla observado y derivado, la autoridad del modelo si hay algo declarado. El pedido sigue igual: que un cambio del lote pueda traer su propia authority, para sellar cada documento según la tabla de IR05.
