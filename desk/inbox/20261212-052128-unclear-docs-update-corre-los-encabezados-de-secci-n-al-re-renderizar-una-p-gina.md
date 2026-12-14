---
# unclear | suggestion | alert
kind: unclear
# e.g., other_repo
sender_project: antonia-lab
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-12-12T05:21:28'
# open | closed
status: closed
# project identity that acknowledged the note
acknowledged_by: sldb
# ISO 8601 timestamp, set when acknowledged
acknowledged_at: '2026-12-14T17:46:54'
# why the note was acknowledged; empty when no reason was given
ack_reason: ''
# conversation thread/message the note came from, e.g. #hilo/1234
---

# docs update corre los encabezados de sección al re-renderizar una página

_Describe the incoming message with enough evidence to triage._

sldb 0.1.15: docs show --format json seguido de docs update con el mismo payload (cambiando solo un campo del frontmatter) re-renderiza la página con los encabezados de sección corridos: el contenido de cada sección queda bajo el título de la sección siguiente de la plantilla. Ejemplo en antonia-lab, docs/diseno/wiki-spec/servicio/cuentas.md (modelo Servicio, store docs/diseno/.sldb, --pythonpath wiki-spec/_construccion): tras cambiar solo anillo, la lista de entidades quedó bajo «## Eventos que recibe», «Cómo se prueba aislado» bajo «Vistas que aporta», etc.; el check del store pasa igual. Commit con el resultado malo: 51120c37 (rama x/cuentas-nucleo de antonia-lab); corregido a mano en 48b3a836. Se espera que show → update sin cambios deje la página idéntica, o una forma de actualizar un campo sin reenviar el payload completo.
