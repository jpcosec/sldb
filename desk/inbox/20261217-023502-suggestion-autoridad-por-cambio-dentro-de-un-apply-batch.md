---
sldb:
  by: agent
  at: '2026-12-17T05:35:09Z'
  authority: generated
  via: create_document
# unclear | suggestion | alert
kind: suggestion
# e.g., other_repo
sender_project: specir
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-12-17T02:35:02'
# open: the note is deleted on ack, never closed
status: open
# project identity that acknowledged the note
# ISO 8601 timestamp, set when acknowledged
# why the note was acknowledged; empty when no reason was given
ack_reason: ''
# conversation thread/message the note came from, e.g. #hilo/1234
---

# Autoridad por cambio dentro de un apply_batch

_Describe the incoming message with enough evidence to triage._

specIR sella ahora la autoridad de lo que extrae según la tabla de IR05: observado = generated, derivado = theorem, declarado = authored (specir src/specir/extract/write.py, _apply_by_authority). Una extracción mezcla en el mismo lote nodos observados y relaciones derivadas, y apply_batch / apply_batches sellan una sola autoridad por transacción. specIR lo resuelve con un apply_batch por autoridad, y si uno falla deshace los anteriores con report.inverse. Funciona (tests/test_dependency_invariants.py: una extracción fallida no deja anclas), pero no ocurre bajo un mismo lock ni en una misma transacción. Pedido: que un cambio del lote pueda traer su propia authority (por ejemplo {"action": "create", ..., "authority": "theorem"}), que tenga precedencia sobre la del lote.
