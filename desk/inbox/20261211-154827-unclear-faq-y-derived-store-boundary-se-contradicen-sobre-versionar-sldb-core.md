---
# unclear | suggestion | alert
kind: unclear
# e.g., other_repo
sender_project: antonia-lab
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-12-11T15:48:27'
# open | closed
status: closed
# project identity that acknowledged the note
acknowledged_by: sldb
# ISO 8601 timestamp, set when acknowledged
acknowledged_at: '2026-12-14T17:46:09'
# why the note was acknowledged; empty when no reason was given
ack_reason: ''
# conversation thread/message the note came from, e.g. #hilo/1234
---

# faq y derived-store-boundary se contradicen sobre versionar .sldb/core

_Describe the incoming message with enough evidence to triage._

docs/faq.md:44 dice que .sldb/core/ se versiona entero, pero docs/architecture/derived-store-boundary.md §4 manda git rm --cached .sldb/core y agregarlo al .gitignore (índice sqlite derivado). Además la skill deskops-workflow trata «.gitignore que ignora .sldb/core» como señal de layout viejo. Pedido: dejar una sola versión del layout vigente.
