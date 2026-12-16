---
sldb:
  by: agent
  at: '2026-12-16T19:59:10Z'
  authority: generated
  via: create_document
# unclear | suggestion | alert
kind: suggestion
# e.g., other_repo
sender_project: deskops
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-12-16T16:59:00'
# open: the note is deleted on ack, never closed
status: open
# project identity that acknowledged the note
# ISO 8601 timestamp, set when acknowledged
# why the note was acknowledged; empty when no reason was given
ack_reason: ''
# conversation thread/message the note came from, e.g. #hilo/1234
---

# sldb.api: correr un ViewDoc empaquetado sobre un store sin guardarlo

_Describe the incoming message with enough evidence to triage._

deskops2 trae sus ViewDoc (board, task, drawer, inbox, agents) en su paquete. En un store que ya tiene un ViewDoc con el mismo nombre (de un paquete anterior) run_view corre el guardado, y no se puede reemplazar sin reinstalar. Hoy deskops2 lo resuelve importando sldb.stores.open_store.open_store, sldb.views.run_view.run_section y sldb.views.view_links.view_needs_linked (deskops-wt-ui, deskops2/operations/_vistas_forma.py), lo que rompe la regla de usar solo la raíz de sldb.api. Pedido: run_view (o una función hermana en sldb.api) que reciba el ViewDoc como documento/payload en vez de un nombre guardado, con los mismos params y resultado (version por fila incluida). Avisen el sha y deskops2 deja los imports internos.
