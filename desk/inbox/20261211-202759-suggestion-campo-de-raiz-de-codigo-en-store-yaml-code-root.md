---
# unclear | suggestion | alert
kind: suggestion
# e.g., other_repo
sender_project: antonia-lab
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-12-11T20:27:59'
# open | closed
status: closed
# project identity that acknowledged the note
acknowledged_by: sldb
# ISO 8601 timestamp, set when acknowledged
acknowledged_at: '2026-12-14T17:46:45'
# why the note was acknowledged; empty when no reason was given
ack_reason: ''
# conversation thread/message the note came from, e.g. #hilo/1234
---

# Campo de raiz de codigo en store.yaml (code_root)

_Describe the incoming message with enough evidence to triage._

Contexto: antonia-lab tiene dos stores, docs/diseno/.sldb (la wiki) y .sldb en la raiz del repo (el desk). Los anclajes a codigo (code:<ruta>::<nombre>) se resuelven relativos a project_root(store) = store.resolve().parent (src/sldb/store/layout.py), asi que un store dentro de docs/diseno solo ancla rutas relativas a docs/diseno. El codigo vive en la raiz del repo, y la unica salida fue guardar los CodeAnchorDoc en el store de la raiz. Pedido: un campo opcional en store.yaml, por ejemplo code_root: ../.., que fije la raiz de las referencias code: de ese store (anchors record, anchors check, resolve_pointers), para que un store que vive en una subcarpeta ancle codigo del repo sin duplicar anclajes en otro store. Hoy anchors record --pythonpath no cambia la raiz.
