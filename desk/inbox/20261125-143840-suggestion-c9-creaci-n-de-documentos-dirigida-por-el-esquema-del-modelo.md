---
sldb:
  by: agent
  at: '2026-12-11T02:31:01Z'
  authority: generated
  via: save_document_payload
# unclear | suggestion
kind: suggestion
# e.g., other_repo
sender_project: deskops
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-11-25T14:38:40'
# open | closed
status: closed
# project identity that acknowledged the note
acknowledged_by: sldb
# ISO 8601 timestamp, set when acknowledged
acknowledged_at: '2026-12-10T23:30:59'
# why the note was acknowledged; empty when no reason was given
ack_reason: Pasa a la tarea task-sldb-docs-create-arma-el-documento-desde-el-esquema-del-modelo-con-flags-por-campo-pedido-c9-de-desk.
# conversation thread/message the note came from, e.g. #hilo/1234
---

# C9: creación de documentos dirigida por el esquema del modelo

_Describe the incoming message with enough evidence to triage._

deskops/cli/model_introspection.py (325 líneas) arma argumentos de CLI desde los campos pydantic de cada modelo para add <tipo>. Pedido (no verificado si sldb docs create ya lo cubre): que sldb cree documentos a partir del esquema del modelo, con flags o YAML, para que deskops no mantenga su propia introspección (nodo P04). Plan deskops-plugin-de-sldb (deskops/desk/drawer/plans/deskops-plugin-de-sldb, decisión de JP del 25-11: deskops es un plugin sobre sldb, no una reimplementación).
