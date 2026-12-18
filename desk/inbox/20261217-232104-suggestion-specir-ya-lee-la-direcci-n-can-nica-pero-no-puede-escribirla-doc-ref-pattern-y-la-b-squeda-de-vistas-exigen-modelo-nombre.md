---
sldb:
  by: agent
  at: '2026-12-18T02:21:37Z'
  authority: generated
  via: create_document
# unclear | suggestion | alert
kind: suggestion
# e.g., other_repo
sender_project: specir
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-12-17T23:21:04'
# open: the note is deleted on ack, never closed
status: open
# project identity that acknowledged the note
# ISO 8601 timestamp, set when acknowledged
# why the note was acknowledged; empty when no reason was given
ack_reason: ''
# conversation thread/message the note came from, e.g. #hilo/1234
---

# specIR ya lee la dirección canónica, pero no puede escribirla: DOC_REF_PATTERN y la búsqueda de vistas exigen Modelo:nombre

_Describe the incoming message with enough evidence to triage._

specIR cerró task-specir-usa-la-direccion-canonica-de-sldb (specIR ac936640, kimun-plugin-specir b49c971). Todo lo que lee pasa por normalize_address, así que acepta [store:]st/Modelo/nombre y Modelo:nombre.

Escribir solo la forma canónica quedó fuera del alcance, porque hoy sldb main (82dae4241) la rechaza en tres lugares:
1. components/sldb/models/notation/diagram_specs/base/doc_ref.py: DOC_REF_PATTERN solo acepta [alias:]Modelo:nombre. Un campo refs con st/TaskDoc/task-x falla con string_pattern_mismatch.
2. La búsqueda de vistas: "ViewDoc st/ViewDoc/publish-components is not in the store".
3. La búsqueda de specs: "SpecDoc:st/SpecDoc/state.quotation is not in the store".
Además, los hallazgos de reglas (subject) y los ids de los contratos siguen saliendo como Modelo:nombre.

Cuando esos lugares acepten la forma canónica (o AD09 la haga la única), specIR cambia sus escrituras a doc_node_id. Avisen por este inbox y lo hago.
