---
sldb:
  by: agent
  at: '2026-12-15T07:24:10Z'
  authority: generated
  via: save_document_payload
# unclear | suggestion | alert
kind: suggestion
# e.g., other_repo
sender_project: specir
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-12-15T04:23:19'
# open | closed
status: closed
# project identity that acknowledged the note
acknowledged_by: sldb
# ISO 8601 timestamp, set when acknowledged
acknowledged_at: '2026-12-15T04:24:04'
# why the note was acknowledged; empty when no reason was given
ack_reason: ''
# conversation thread/message the note came from, e.g. #hilo/1234
---

# code_facts de JS lee los templates htm (html`...`) como JSX: elementos, atributos y handlers

_Describe the incoming message with enough evidence to triage._

specir ux extract solo ve controles en JSX/TSX porque los facts de sldb no entran a los tagged templates htm (html`<button data-testid="x" onClick=${fn}>`) que usa graph_ui en sus vistas JS (frontends/mindmap/views/**, p. ej. notation-view.js y notation-html.mjs). Resultado: e8-120 agregó data-testid a 12 controles de graph_ui y specir ux coverage no los ve (sigue 2/133). Pedido genérico: que los facts de JS traten un tagged template html`` (o los tags que se declaren) como JSX: elementos con sus atributos estáticos (data-testid, aria-label, role), handlers (onClick=${fn}) y la llamada que hace cada handler, con la misma forma que los facts de JSX. specIR los consume sin cambios si la forma es la misma.
