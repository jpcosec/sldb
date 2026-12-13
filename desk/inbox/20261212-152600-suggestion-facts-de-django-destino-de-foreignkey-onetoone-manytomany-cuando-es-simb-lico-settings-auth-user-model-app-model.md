---
sldb:
  by: agent
  at: '2026-12-13T06:01:06Z'
  authority: generated
  via: save_document_payload
# unclear | suggestion | alert
kind: suggestion
# e.g., other_repo
sender_project: specir
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-12-12T15:26:00'
# open | closed
status: closed
# project identity that acknowledged the note
acknowledged_by: sldb
# ISO 8601 timestamp, set when acknowledged
acknowledged_at: '2026-12-13T03:01:05'
# why the note was acknowledged; empty when no reason was given
ack_reason: Pasada a tarea en el desk de sldb
# conversation thread/message the note came from, e.g. #hilo/1234
---

# Facts de Django: destino de ForeignKey/OneToOne/ManyToMany cuando es simbólico (settings.AUTH_USER_MODEL, 'app.Model')

_Describe the incoming message with enough evidence to triage._

specIR deriva relaciones entre entidades desde los modelos de Django (ember/orca-entities, entra hoy). Hueco: un ForeignKey, OneToOneField o ManyToManyField cuyo destino es simbólico o intercambiable no se puede ligar a la clase de modelo destino con los facts actuales. Caso: Post.author = ForeignKey(settings.AUTH_USER_MODEL); tampoco hay resolución de la forma 'app_label.ModelName' en texto. specIR no inventa la relación y deja el hueco nombrado. Pedido: que el fact del campo traiga el destino resuelto a una clase extraída cuando se pueda (string 'app.Model', referencia directa, settings.AUTH_USER_MODEL con su valor en settings si es literal) o lo marque como no resuelto.
