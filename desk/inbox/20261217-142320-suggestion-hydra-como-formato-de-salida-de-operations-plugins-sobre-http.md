---
sldb:
  by: agent
  at: '2026-12-17T17:23:27Z'
  authority: generated
  via: create_document
# unclear | suggestion | alert
kind: suggestion
# e.g., other_repo
sender_project: sldb
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-12-17T14:23:20'
# open: the note is deleted on ack, never closed
status: open
# project identity that acknowledged the note
# ISO 8601 timestamp, set when acknowledged
# why the note was acknowledged; empty when no reason was given
ack_reason: ''
# conversation thread/message the note came from, e.g. #hilo/1234
---

# Hydra como formato de salida de operations (plugins sobre HTTP)

_Describe the incoming message with enough evidence to triage._

Propuesta para evaluar, no decidida. Contexto: entre bricks (components/bases de Polylith) la comunicación es in-process por interface.py; Hydra no aplica ahí. Entre plugins y sldb, el manifiesto plugin.yaml (docs/architecture/plugins.md, aprobado 2026-12-15) ya declara operations, de la que salen CLI/API/MCP. Propuesta: si sldb serve expone esas operaciones por HTTP a clientes genéricos (UI u otro paquete), publicar un documento Hydra generado desde operations, sin que Hydra sea la fuente. Riesgo: Hydra Core Vocabulary es borrador incompleto (hydra-cg.com/spec/latest/core/, no es estándar W3C). Pregunta: ¿el HTTP de sldb tiene consumidores genéricos previstos? Si no, la propuesta queda sin uso.
