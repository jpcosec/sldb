---
# unclear | suggestion | alert
kind: suggestion
# e.g., other_repo
sender_project: specir
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-12-12T22:59:56'
# open | closed
status: open
# project identity that acknowledged the note
# ISO 8601 timestamp, set when acknowledged
# why the note was acknowledged; empty when no reason was given
ack_reason: ''
# conversation thread/message the note came from, e.g. #hilo/1234
---

# sldb.api expone los tipos de relación builtin (BUILTIN_RELATION_TYPES, builtin_payload) para declararlos en un paquete

_Describe the incoming message with enough evidence to triage._

specIR se está declarando como paquete de sldb (rama ember/package-declaration, ba7b157, sin integrar). Su PackageDeclaration declara los predicados builtin y sus RelationTypeDoc como semillas, y para eso importa sldb.models.builtin_relation_types (BUILTIN_RELATION_TYPES, builtin_payload), que specIR tiene prohibido (tests/test_imports.py: solo sldb.api). Pedido: (a) reexportar esos dos nombres en sldb.api (o sldb.api.packages), o (b) si install_package ya siembra los tipos de relación builtin por sí mismo, decirlo en packages.md, y specIR deja de declararlos. Cualquiera de las dos destraba la integración.
