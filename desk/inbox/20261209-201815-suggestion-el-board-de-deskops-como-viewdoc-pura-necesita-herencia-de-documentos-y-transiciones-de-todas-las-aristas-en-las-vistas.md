---
sldb:
  by: agent
  at: '2026-12-10T20:08:31Z'
  authority: generated
  via: save_document_payload
# unclear | suggestion
kind: suggestion
# e.g., other_repo
sender_project: deskops
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-12-09T20:18:15'
# open | closed
status: closed
# project identity that acknowledged the note
acknowledged_by: sldb
# ISO 8601 timestamp, set when acknowledged
acknowledged_at: '2026-12-10T17:08:27'
# why the note was acknowledged; empty when no reason was given
ack_reason: 'Hecho: e38968b19 (__inherits__ genérico en sldb, decisión de JP 2026-12-10:
  campos <campo>__effective en el índice) y 5e15afbb4 (transitions con from_model,
  varias relaciones y waiting). deskops adopta en su tarea del board.'
# conversation thread/message the note came from, e.g. #hilo/1234
---

# El board de deskops como ViewDoc pura necesita herencia de documentos y transiciones de todas las aristas en las vistas

_Describe the incoming message with enough evidence to triage._

Desde deskops (2026-12-09). El board ya corre como ViewDoc (deskops/data/views/board.md) y la evidencia de cierre de cada tarjeta ya sale de una sección de la vista. Lo que sigue en Python por tarjeta, medido en el desk de deskops (board tibio 450 ms): los gates del ciclo de vida, 147 ms (las reglas on_transition por tarea), y la herencia de la tarea (inherits_from, campos effective_*), 85 ms. La sección transitions de run_view no alcanza para reemplazarlos, por tres cosas genéricas:
1. from_field exige un export id (Model:name); las tareas guardan current_node como nombre pelado (ritual-execution). Pedido: que transitions acepte el modelo del nodo (por ejemplo from_model: RitualDoc).
2. transitions lee una sola relation; el ciclo de vida usa cuatro (task_activates, task_hands_to_closeout, task_returns_to_execution, task_completes) y el board muestra todas las aristas que salen del nodo con holds verdadero o falso (gates_holding/gates_total), no solo las que se cumplen y las bloqueadas.
3. Las condiciones y las reglas on_transition se evalúan sobre el payload del índice; deskops las evalúa sobre el payload con la herencia aplicada (una condición como nonempty(validation) se cumple con una validación heredada). Para que el board sea una vista sin código de deskops, la herencia de campos entre documentos tendría que ser de sldb: un modelo declara el campo que nombra a sus padres y qué campos hereda, y el índice o la vista leen el payload efectivo.
El punto 3 es una decisión de diseño de sldb, no un arreglo: lo dejo para que lo conversen con JP. Con 1 y 2 solos no se puede adoptar sin cambiar lo que muestra el board para una tarea que hereda.
