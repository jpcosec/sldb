---
sldb:
  by: agent
  at: '2026-12-12T15:35:39Z'
  authority: generated
  via: save_document_payload
# unclear | suggestion | alert
kind: suggestion
# e.g., other_repo
sender_project: specir
# e.g., target_repo
target_project: sldb
# ISO 8601 timestamp
created_at: '2026-12-12T12:34:47'
# open | closed
status: closed
# project identity that acknowledged the note
acknowledged_by: sldb
# ISO 8601 timestamp, set when acknowledged
acknowledged_at: '2026-12-12T12:35:38'
# why the note was acknowledged; empty when no reason was given
ack_reason: Pasa a tarea
# conversation thread/message the note came from, e.g. #hilo/1234
---

# Facts de código: rutas de router JSX (Route path/element, Link to)

_Describe the incoming message with enough evidence to triage._

specIR extrae pantallas y navegación de un frontend React (ember/screens-ifml, entra hoy). Con los facts actuales no puede saber qué componente sirve cada ruta: <Route path="/posts" element={<PostsPage/>}/> y <Link to="/posts"> no dejan hecho alguno (ni handler ni call con la ruta). Hoy la pantalla de un componente queda con route desconocida y la pantalla destino se crea desde la ruta literal de navigate(). Pedido: un hecho de sldb para rutas de router JSX (path, componente del element, archivo y línea) y para Link/NavLink con su to literal.
