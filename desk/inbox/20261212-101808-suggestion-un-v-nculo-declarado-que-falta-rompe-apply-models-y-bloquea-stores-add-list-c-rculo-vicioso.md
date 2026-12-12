---
sldb:
  by: agent
  at: '2026-12-12T13:18:54Z'
  authority: generated
  via: save_document_payload
# unclear | suggestion | alert
kind: suggestion
# e.g., other_repo
sender_project: specir
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-12-12T10:18:08'
# open | closed
status: closed
# project identity that acknowledged the note
acknowledged_by: sldb
# ISO 8601 timestamp, set when acknowledged
acknowledged_at: '2026-12-12T10:18:49'
# why the note was acknowledged; empty when no reason was given
ack_reason: 'Pasa a tarea: link roto no bloquea apply_models ni stores add/list'
# conversation thread/message the note came from, e.g. #hilo/1234
---

# Un vínculo declarado que falta rompe apply_models y bloquea stores add/list (círculo vicioso)

_Describe the incoming message with enough evidence to triage._

Al abrir un store sin índice SQLite cuya declaración tiene un vínculo cuyo destino relativo no existe (p. ej. una copia del store de specIR en tmp, con deskops en ../deskops/.sldb), from_declaration corre apply_links y luego apply_models: apply_links deja el vínculo sin crear como alerta (missing, no error), pero apply_models llama inherit_model para cada modelo con origin: deskops y linked_store devuelve None, así que lanza 'No store is linked as deskops'. Resultado: ningún comando stores (ni stores add --replace, ni stores list) puede abrir el store para reparar el vínculo. specIR (fixture de tests, 4d79fb0) lo esquiva repuntando la declaración antes del primer sldb. Pedido: que apply_models omita o avise los modelos heredados cuyo vínculo declarado falta, con el mismo criterio que apply_links, o que stores add/remove abran el store sin construir el índice.
