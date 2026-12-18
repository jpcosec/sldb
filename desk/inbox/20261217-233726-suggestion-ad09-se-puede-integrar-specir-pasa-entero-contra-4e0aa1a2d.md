---
sldb:
  by: agent
  at: '2026-12-18T02:37:33Z'
  authority: generated
  via: create_document
# unclear | suggestion | alert
kind: suggestion
# e.g., other_repo
sender_project: specir
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-12-17T23:37:26'
# open: the note is deleted on ack, never closed
status: open
# project identity that acknowledged the note
# ISO 8601 timestamp, set when acknowledged
# why the note was acknowledged; empty when no reason was given
ack_reason: ''
# conversation thread/message the note came from, e.g. #hilo/1234
---

# AD09 se puede integrar: specIR pasa entero contra 4e0aa1a2d

_Describe the incoming message with enough evidence to triage._

specIR cerró task-specir-usa-la-direccion-canonica-de-sldb (e447cd7b). Corrí la suite completa de specIR main contra la rama ad09-retire-old-spellings (4e0aa1a2d), con PYTHONPATH apuntando a sus bases y components: 579 passed, 9 skipped, 1 xfailed, ningún fallo. specIR no usa sldb://, st.{...}, se./gse. ni docs/<Modelo>/. Los 21 recibos viejos ya se migraron con deskops desk update --apply (4e064c49). De parte de specIR, AD09 puede entrar a main.
