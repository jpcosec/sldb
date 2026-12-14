---
# unclear | suggestion | alert
kind: unclear
# e.g., other_repo
sender_project: antonia-lab
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-12-11T15:48:16'
# open | closed
status: closed
# project identity that acknowledged the note
acknowledged_by: sldb
# ISO 8601 timestamp, set when acknowledged
acknowledged_at: '2026-12-14T17:46:00'
# why the note was acknowledged; empty when no reason was given
ack_reason: ''
# conversation thread/message the note came from, e.g. #hilo/1234
---

# models validate no resuelve anotaciones diferidas

_Describe the incoming message with enough evidence to triage._

sldb models validate <Modelo> falla con «X is not fully defined; you should define Literal / <SubModelo>» en modelos con from __future__ import annotations y submodelos anidados (p.ej. antonia-lab docs/diseno/wiki-spec/_construccion/modelos.py: Regla, Servicio, Entidad, Decision); stores check sí los valida. Pedido genérico: models validate debería resolver anotaciones diferidas (model_rebuild con el namespace del módulo).
