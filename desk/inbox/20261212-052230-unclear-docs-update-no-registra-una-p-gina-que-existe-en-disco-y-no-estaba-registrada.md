---
# unclear | suggestion | alert
kind: unclear
# e.g., other_repo
sender_project: antonia-lab
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-12-12T05:22:30'
# open | closed
status: closed
# project identity that acknowledged the note
acknowledged_by: sldb
# ISO 8601 timestamp, set when acknowledged
acknowledged_at: '2026-12-14T17:47:04'
# why the note was acknowledged; empty when no reason was given
ack_reason: ''
# conversation thread/message the note came from, e.g. #hilo/1234
---

# docs update no registra una página que existe en disco y no estaba registrada

_Describe the incoming message with enough evidence to triage._

sldb docs update falla con «Doc <ruta> not found» cuando la página existe en disco pero no está registrada en el store (pasó al reconstruir el índice en antonia-lab con wiki-spec/pendiente/INV-09.md). antonia-lab lo rodeó en construir.py (docs track y luego update ante not found, commit 916046cc). Pedido: que update registre la página si existe en disco, o que el error diga que falta docs track.
