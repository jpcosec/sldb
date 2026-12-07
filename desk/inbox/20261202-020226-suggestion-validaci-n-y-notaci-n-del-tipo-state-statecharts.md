---
# unclear | suggestion
kind: suggestion
# e.g., other_repo
sender_project: Chatbot_Infra
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-12-02T02:02:26'
# open | closed
status: open
# project identity that acknowledged the note
# ISO 8601 timestamp, set when acknowledged
# why the note was acknowledged; empty when no reason was given
ack_reason: ''
# conversation thread/message the note came from, e.g. #hilo/1234
---

# Validación y notación del tipo state (statecharts)

_Describe the incoming message with enough evidence to triage._

Pedido sobre diagram_specs/state y notations:
1. Validador de state: árbol de contains bien formado, una sola inicial por región, estado final alcanzable.
2. Al sincronizar (notations sync), la guarda de una transición state va a attributes.guard y condition queda vacío; en sequence va a condition. Unificar.
3. El mensaje de notations/spec-invalid todavía sugiere 'spec2viz diagram schema'; debería decir 'specir diagram schema'.
4. Notación statechart: glifos para estado final, separador de regiones paralelas e historia.
