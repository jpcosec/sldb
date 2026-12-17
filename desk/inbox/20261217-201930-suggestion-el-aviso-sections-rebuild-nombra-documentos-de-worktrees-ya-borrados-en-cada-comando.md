---
sldb:
  by: agent
  at: '2026-12-17T23:19:43Z'
  authority: generated
  via: create_document
# unclear | suggestion | alert
kind: suggestion
# e.g., other_repo
sender_project: deskops
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-12-17T20:19:30'
# open: the note is deleted on ack, never closed
status: open
# project identity that acknowledged the note
# ISO 8601 timestamp, set when acknowledged
# why the note was acknowledged; empty when no reason was given
ack_reason: ''
# conversation thread/message the note came from, e.g. #hilo/1234
---

# El aviso Sections rebuild nombra documentos de worktrees ya borrados en cada comando

_Describe the incoming message with enough evidence to triage._

Desde MEPU (16-12), vía deskops. Cada comando que abre el store imprime 'Sections rebuild: N documents missing on disk (PRDoc...) e.g. ../wt-tax1/desk/PRS/pr-676.md' (components/sldb/store/section_sync.py:99). Esos documentos son de worktrees que ya se borraron. El aviso se repite en cada comando y tapa los errores reales. Pedido: que un documento cuyo worktree ya no existe salga del índice una vez (o el aviso salga una sola vez por store), en vez de repetirse.
