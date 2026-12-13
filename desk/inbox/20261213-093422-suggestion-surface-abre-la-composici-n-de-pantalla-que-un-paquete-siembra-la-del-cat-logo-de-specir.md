---
sldb:
  by: agent
  at: '2026-12-13T14:01:02Z'
  authority: generated
  via: save_document_payload
# unclear | suggestion | alert
kind: suggestion
# e.g., other_repo
sender_project: specir
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-12-13T09:34:22'
# open | closed
status: closed
# project identity that acknowledged the note
acknowledged_by: sldb
# ISO 8601 timestamp, set when acknowledged
acknowledged_at: '2026-12-13T11:00:52'
# why the note was acknowledged; empty when no reason was given
ack_reason: Pasó a tarea en el desk de sldb; queda bloqueada hasta que JP libere el
  contrato de editores (compositor de surface)
# conversation thread/message the note came from, e.g. #hilo/1234
---

# surface abre la composición de pantalla que un paquete siembra (la del catálogo de specIR)

_Describe the incoming message with enough evidence to triage._

specIR va a sembrar con install la composición de la pantalla de su catálogo como documento de un modelo que registra (como permite 6b0cb0e95): categorías con sus diagramas, un editor de grafo y un editor de texto ligado al nodo seleccionado. Falta del lado de surface leer ese documento y montar la pantalla (el compositor del plan superficie-como-contrato-de-editores). Pedido: que surface acepte una composición de pantalla sembrada por un paquete; specIR se adapta al formato que defina surface. Cuando exista, specIR borra su página HTML del catálogo.
