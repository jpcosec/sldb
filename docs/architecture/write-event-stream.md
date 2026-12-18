# Escuchar el store: suscripciones y stream de eventos de escritura

Estado: **decidida el 2026-12-14** por Claude con delegación explícita de JP ("dale, confío en tu criterio"): opción C por fases (§5). Sin código todavía; la fase 1 es la primera tarea de implementación.

## 0. Paso previo: qué ya existe (y qué parte de la tarea ya quedó vieja)

Buscar un documento de decisión previo sobre este tema en `docs/` (grep por
`suscripc|subscription`, `inotify`, `event-stream`, `Server-Sent`, `SSE`, `stream de eventos`,
`escucha`) no devuelve ninguno: el tema está planteado en la nota del inbox
(`desk/inbox/20261114-115028-...`) y en la tarea enlazada, sin decisión escrita. Esta
propuesta no duplica ninguna.

Dos piezas cruzadas por la tarea ya avanzaron desde el inbox y acotan lo que falta:

- **La brecha del journal (inbox 20261114-074447, brecha 9 de IR01) quedó cubierta en su
  forma de consulta.** El registro de lotes de `apply_batch` (`components/sldb/store/write_journal.py`,
  un JSON por lote en `.sldb/core/write_journal/`) y `sldb.api.recent_writes`
  (`components/sldb/stores/recent_writes.py`, que lo fusiona con el sello de procedencia de
  `create_document`/`save_document_payload`) responden «qué cambió últimamente, con fecha y
  actor» sin caminar git. Lo que no dan es un *aviso*: hay que ir a preguntar. La decisión de
  fondo sigue en [journal-authority.md](journal-authority.md): el journal de escrituras
  sueltas fue retirado el 2026-11-04 y el árbol (más git) es la autoridad; cualquier stream
  nuevo no debe resucitar un segundo registro de escrituras sin commit como fuente de verdad.
- **El log de señales del MCP ya existe como fichero, no como stream.**
  `bases/sldb/mcp/signals/log.py` apila una línea JSON por señal en
  `<project>/.sldb_cache/signals.jsonl` y `list_signals` (`bases/sldb/mcp/signals/tools.py`) lo
  lee paginado (ver [mcp.md](mcp.md) §Signals). Vive en la caché a propósito: registrar una
  señal a nivel 0 no escribe ningún documento trackeado.

Lo que sigue vigente y sin resolver es lo propio de esta tarea: **(1)** si el evento nace en
la escritura o en la observación del árbol, **(2)** dónde se declara la suscripción,
**(3)** cómo se expone (API pública y `sldb serve`), y **(4)** si un solo stream sirve al
journal, a las señales y a las notas entrantes.

## 1. Piezas existentes sobre las que se puede construir

| Pieza | Qué ya resuelve | Límite para esta tarea |
| --- | --- | --- |
| `components/sldb/store/write_journal.py` + `recent_writes` | Evento por documento de cada lote de `apply_batch` (actor, hora, `batch_id`, `after_hash`, `reverted_at`) y de cada alta/guardado directo con sello de procedencia | Solo escrituras por la API de este store; nada de lo que llega por `git pull` ni de ediciones a mano sin sello |
| `components/sldb/stores/documents/transaction.py` / `apply_batch.py` | El punto único por el que pasa toda escritura (con rollback: lo revertido no debe emitir nada) | El emisor sería el proceso que escribe; un mensaje que llega por pull en otra máquina no pasa por ahí |
| `components/sldb/stores/documents/document_history.py`, `components/sldb/stores/store_changes.py` | El pasado commiteado por documento y el diff árbol↔índice (`data_mutation`, stale) sin abrir el store | Son consultas; no empujan ni recuerdan un cursor entre llamadas |
| `bases/sldb/mcp/signals/log.py` (`signals.jsonl`) | Registro append-only ya en producción, con cursor natural (nº de línea) | Es caché derivada del nivel 0 del MCP, no estado del store; no debe mezclarse con documentos trackeados |
| `components/sldb/models/rule_doc.py` (`moment: on_write \| on_transition \| on_check \| on_delete`) | Vocabulario de «cuándo» sobre documentos, evaluado al escribir/comprobar ([rules.md](rules.md)) | Un momento nuevo aquí significa *validar* en ese momento; una suscripción no debe poder rechazar una escritura |
| `components/sldb/models/notation/view_doc.py` | Selector portable (`nodes: {model, where}`, `where` de `sldb find`) que ya evalúa graph_ui vía `sldb.api.graph` | Una vista es una proyección de lectura (qué se dibuja), no un interés declarado ni lleva destinatario |
| `bases/sldb/cli/serve/routes.py` + `http_server.py` + `commands/serve.py` | Transporte HTTP (`ThreadingHTTPServer`), auth por token opcional, rutas `GET/POST` con envelope `{ok, error}`; cada request ya barre la firma del store | `dispatch()` devuelve un payload cerrado por request; un stream SSE necesita escribir por trozos en una conexión larga |
| `components/sldb/api/kimun_bridge.py` (solo lectura) | Puente read-only al workspace kimun; sus fichas describen sensorización por Merkle que «detecta mutaciones de topología» | Es una dependencia de otro motor (Clojure, resident por socket); acoplar el núcleo de sldb a ese proceso para avisar de un alta es desproporcionado hoy |

Estándares considerados, sin adoptar ninguno entero:

- **CloudEvents 1.0** (atributos `id`, `source`, `type`, `time`, `subject`, `data`): es solo
  el sobre del evento. Tomar esos nombres para el evento de sldb haría el stream legible
  fuera de sldb sin pagar un mapeo RDF/JSON-LD.
- **Server-Sent Events** (WHATWG HTML, `text/event-stream`): el transporte de empuje que un
  navegador/`EventSource` ya habla; graph_ui podría consumirlo sin dependencias nuevas.
- **PROV-O**: ya es el vocabulario de procedencia del spec de sldb (`by`/`at`/`via`); el
  evento lo reutiliza tal cual, no introduce otro.
- **LSP `workspace/didChangeWatchedFiles`**: buena analogía de «el cliente declara globs y el
  servidor avisa», mal transporte (stdio, un editor, una sesión). Se toma la idea (la
  suscripción declara el selector), no el protocolo.
- **W3C Web Annotation**: en sldb ya nombra anclas a selecciones
  (`components/sldb/models/code_anchor_doc.py`), no eventos del store; aplicarla aquí sería un
  segundo uso confuso del mismo nombre.
- **SPARQL Update**: exigiría pensar el store como grafo RDF con protocolo de actualización;
  no es el modelo de documento de sldb ni compra nada para avisar de un alta.

## 2. Opciones

Las tres opciones resuelven las cuatro preguntas de la tarea (fuente del evento, declaración
de la suscripción, exposición, unificación de los tres cruces) de formas distintas. En todas,
**sldb solo emite el evento**: ejecutar al agente que reacciona es del consumidor.

### Opción A — El evento sale de la escritura (Transaction)

- **Fuente:** el commit de `Transaction` / `apply_batch` y el guardado directo
  (`create_document`, `save_document_payload`), en el proceso que escribe y bajo el mismo
  cerrojo del store. Lo que se revierte no emite (el snapshot/rollback ya existe).
- **Suscripción:** un modelo propio (ver §3) evaluado en el momento de emitir.
- **Exposición:** lista en memoria por proceso suscriptor + persistencia mínima para quien
  se conecta tarde; por `sldb serve`, un endpoint nuevo junto a `POST /save`.
- **Files que cambiarían:** `components/sldb/stores/documents/transaction.py` (emitir solo al cerrar
  el bloque exterior), `apply_batch.py`, `create_document`/`payload_save_steps`
  (los puntos que hoy sellan procedencia), `components/sldb/store/write_journal.py` si la emisión
  se apoya en su registro, un módulo nuevo de eventos registrado en su eje de
  `contracts/layers.toml`, y `bases/sldb/cli/serve/routes.py`/`http_server.py`.
- **Qué se rompe:** en deskops, el camino feliz (una nota creada por la API en esta máquina)
  avisaría; pero el caso motivador del inbox —mensajes que llegan por `git pull` de otra
  máquina, p. ej. una `InboxNoteDoc` creada por otro desk— **no emitiría nada**, y el fallo
  sería silencioso: un consumidor creería estar escuchando y no estaría. En specIR, cuyo MCP
  escribe por `apply_changes`→`apply_batch`, sí avisaría. En graph_ui, solo los guardados
  por su propio `POST /save`.
- **Costo:** medio. El riesgo no es técnico sino de corrección: hay que documentar «solo
  escrituras por API de este proceso» como límite, y ese límite contradice la motivación.

### Opción B — Mirar el árbol (watcher sobre git / sistema de archivos)

- **Fuente:** un proceso observador (el de `sldb serve`, o el residente del store) que
  detecta cambios por comparativa: nuevo `HEAD` de git, firma de documentos
  (`store_changes`/`live_stale` ya barren el árbol), o eventos inotify del SO. Cada cambio
  observado se traduce a eventos create/update/delete por documento comparando hashes.
- **Suscripción:** un modelo propio (ver §3), evaluado por el observador.
- **Exposición:** el observador es el único emisor; `sldb serve` reparte a los conectados
  (SSE) y la API pública sería en la práctica «pregúntale al observador», o quedaría fuera.
- **Files que cambiarían:** un watcher nuevo (dependencia confinada en `contracts/layers.toml`
  si es inotify —p. ej. `watchdog`— o un bucle de polling propio sobre la firma que ya
  existe), `bases/sldb/cli/serve/routes.py` + `http_server.py` (conexión larga en un hilo del
  `ThreadingHTTPServer`), y traducción de diffs con apoyo en
  `components/sldb/store/write_journal.py`/`document_history.py` para nombrar actor y lote cuando
  el cambio viene commiteado.
- **Qué se rompe:** deskops ganaría el aviso por pull (su caso principal), pero el actor de
  una edición sin commit es desconocido y el de un pull es el autor del commit, que no es
  necesariamente quien escribió la nota; hay que aceptar eventos con `by: null`. En specIR,
  un segundo proceso observando el mismo store mientras el MCP escribe introduce una
  ventana de duplicados (el lote y el diff de árbol dicen lo mismo) que hay que deduplicar.
  En graph_ui, el coste es de conexión: una pestaña con SSE abierto ocupa un hilo del
  servidor y necesita reconexión con cursor (`Last-Event-ID`) o pierde eventos.
- **Costo:** medio-alto. Inotify no es portable (red, otros SO); el polling evita la
  dependencia pero suma latencia y un proceso que debe estar vivo para que haya aviso, cosa
  que el modelo actual de sldb (cada comando es un proceso corto) no garantiza.

### Opción C — Derivar eventos de la evidencia que ya hay, con cursor (recomendada)

- **Fuente:** ninguna escritura ni ningún watcher *producen* el evento; una función de
  lectura (`sldb.api.events(store, desde=cursor, hasta=None)`) deriva el stream de las tres
  evidencias que el store ya guarda/versiona, fusionadas y deduplicadas como ya hace
  `recent_writes`: (1) el write journal de lotes, (2) el sello de procedencia de altas y
  guardados directos, (3) el rango de git desde el cursor (`HEAD` anterior → actual) para lo
  que llegó por pull o se editó a mano y se commiteó. Cada evento lleva `source`
  (`write_journal` | `provenance` | `git`) para no vender como igual lo que tiene distinta
  fuerza. El cursor es compuesto y opaco: `(orden del write journal, HEAD de git, position
  de signals)` —no un reloj—, así sobrevive a pulls, a quién pregunta y a reinicios.
- **Suscripción:** un modelo propio `SubscriptionDoc` (§3), evaluado al derivar: el stream
  se puede pedir ya filtrado por una suscripción declarada, o sin filtrar.
- **Exposición:** API pública `events(...)` (polling con cursor, testeable sin red) y, en
  `sldb serve`, dos rutas: `GET /events?desde=<cursor>` (el mismo sondeo en JSON) y
  `GET /events/stream` en SSE que por dentro sondea `events()` y empuja lo nuevo, con
  heartbeat y `id:`=cursor para reconexión. Ambos reutilizan la auth y el envelope actuales.
- **Files que cambiarían:** un módulo nuevo de eventos en la capa API (p. ej. el fichero
  nuevo propuesto `components/sldb/stores/events.py`, junto a `recent_writes.py`, reutilizando su fusión en vez
  de duplicarla) registrado en su eje en `contracts/layers.toml`; el modelo
  `SubscriptionDoc` en `components/sldb/models/` con su entrada en el eje de modelos;
  `bases/sldb/cli/serve/routes.py` (rutas nuevas) y `http_server.py`/`responses.py` (escritura
  por trozos para SSE); reexports en `components/sldb/api/__init__.py`. Sin tocar `Transaction`,
  ni el write journal, ni las señales.
- **Qué se rompe:** nada en deskops, specIR ni graph_ui mientras sea aditivo (módulo, modelo
  y rutas nuevos; ningún contrato actual cambia). El coste para ellos es adoptar el cursor:
  deskops pasaría de «sondear el inbox con una sesión» a guardar un cursor opaco por
  suscripción; specIR puede seguir leyendo `list_signals` como hoy (§4); graph_ui puede
  ignorar SSE o usar solo el sondeo. Lo que no se tiene nunca es empuje sin proceso: sin un
  `sldb serve` vivo (o un sondeo del consumidor) nadie despierta, igual que hoy despierta
  una sesión — pero el aviso ya no depende de que alguien *escriba por la API en esta
  máquina*.
- **Costo:** bajo-medio y por fases (§5). Es la única opción que cubre a la vez la escritura
  por API, el pull y la mano sin resucitar el journal retirado ni acoplar sldb a un watcher
  del SO o a kimun.

## 3. Dónde se declara la suscripción (común a las opciones)

La tarea propone tres sitios. Dos se descartan por lo que ya significan en el código:

- **`ViewDoc`** (`components/sldb/models/notation/view_doc.py`): su selector `{model, where}` es
  reutilizable como gramática, pero un `ViewDoc` es una proyección portable para dibujar
  (graph_ui la evalúa sin saber de stores); añadirle «avísame cuando esto cambie» mezcla
  presentación con interés reactivo y no tiene dónde poner destinatario ni cursor.
- **`RuleDoc` con un momento nuevo** (`on_event`, junto a `on_write`/`on_check` en
  `components/sldb/models/rule_doc.py`): los momentos de una regla *juzgan* documentos —un error
  `on_write` rechaza la escritura—; una suscripción no debe poder rechazar nada, y evaluar
  predicados de reglas en cada evento acopla el aviso a la gobernanza del store.
- **Modelo propio `SubscriptionDoc`** (recomendado): nombre de suscripción, selector con la
  misma gramática `where` de las vistas (modelo + predicado sobre el documento y, si hace
  falta, sobre el evento: acción create/update/delete), tipos de evento, y un identificador
  opaco de *quién* escucha (lo pone el consumidor; sldb no conoce agentes). Al ser un
  documento versionado en `.sldb/core/`, la suscripción viaja por git con el store: se
  declara en una máquina y escucha en otra tras un pull, que es el escenario del inbox. En
  sldb el modelo es genérico: no nombra a ningún consumidor; deskops declarará la suya sobre
  su modelo de nota entrante desde su propio store.

## 4. ¿Un solo stream para journal, señales y notas?

**Mismo sobre y mismo transporte; fuentes separadas.** Respuesta a la pregunta cruzada de la
tarea:

- El journal ya no necesita stream propio: `recent_writes`+write journal son el pasado
  consultable; la opción C los reutiliza como fuente (1) y (2) del stream en vez de
  competir con ellos.
- Las señales del MCP pueden entrar en el mismo stream como cuarta fuente
  (`source: "signal"`, cursor = línea de `signals.jsonl`), filtrada solo si se pide
  expresamente. No se promueven a documentos trackeados ni al write journal: viven en
  `.sldb_cache/` y registrarlas a nivel 0 no debe escribir el store (invariante actual de
  [mcp.md](mcp.md)).
- Las notas entrantes son documentos ordinarios: entran como eventos create/update de su
  modelo, sin tipo especial. Que un evento sea «una nota para mí» lo decide la suscripción
  del consumidor (§3), no sldb.

## 5. Recomendación y fases si JP la aprueba

**Opción C, por fases**, porque es la única que responde a las cuatro preguntas sin crear un
segundo registro de escrituras (contra [journal-authority.md](journal-authority.md)), sin
depender de un proceso observador permanente ni de inotify, y sin acoplar sldb a kimun:

1. `sldb.api.events(store, desde=<cursor>)` derivando de las tres evidencias, reutilizando
   la fusión de `recent_writes`, con sobre tipo CloudEvents (`id`/`source`/`type`/`time`/
   `subject`/`data`) y cursor compuesto opaco. Sin red: se testea como cualquier lectura.
2. `SubscriptionDoc` + filtro por suscripción al derivar (selector `where` reutilizado).
3. `sldb serve`: `GET /events` (sondeo) y `GET /events/stream` (SSE sobre el mismo sondeo,
   heartbeat, reanudación por `Last-Event-ID` = cursor).

Cada fase es aditiva y cerrable sola: la fase 1 ya da a un consumidor disciplinado (sondeo
con cursor) todo el aviso sin empuje. Quedarían como tareas de implementación a crear con
deskops tras la aprobación; esta propuesta no las crea ni toca `desk/`.

## 6. Pendiente de JP

- [ ] Elegir la opción A, B o C (recomendada: C por fases).
- [ ] Si C: aprobar que la suscripción sea un modelo propio (`SubscriptionDoc`) y no un
      momento nuevo de `RuleDoc` ni campos en `ViewDoc`.
- [ ] Aceptar el cursor compuesto (orden de write journal + `HEAD` de git + línea de
      señales) y que un evento de origen `git` puede llevar `by: null`; o exigir siempre
      actor y descartar entonces la fuente git.
- [ ] Aceptar que el empuje SSE viva en `sldb serve` (un hilo por conexión en el
      `ThreadingHTTPServer` actual) o pedir un proceso watcher separado, con el coste de
      la opción B.
- [ ] Decidir si las señales del MCP entran en el stream por defecto o solo a petición.

Fuera de alcance en todas las opciones: que sldb ejecute agentes o reparta a destinos
(webhooks, colas): sldb emite el evento y el consumidor actúa. Tampoco hay garantía de
entrega más allá de lo derivable de la evidencia guardada/commiteada: una edición a mano
nunca commiteada ni sellada por la API no genera evento reconstruible, y se dice así en el
`source` del que sí lo hace observable (`store_changes` al abrir el store la reindexa, no la
inventa).

## Decisión (2026-12-14)

Delegada por JP. **Opción C, por fases**, tal como §5:

1. `sldb.api.events(store, desde=<cursor>)` deriva el stream del write journal, el sello de procedencia y el rango de git, con sobre CloudEvents y cursor compuesto opaco.
2. `SubscriptionDoc` genérico en sldb y filtro por suscripción al derivar, con el selector `where` de las vistas.
3. `sldb serve`: `GET /events` y `GET /events/stream` (SSE con reanudación por `Last-Event-ID`).

Un solo sobre y un solo transporte para journal, señales y notas, con fuentes separadas por `source` (§4). sldb emite eventos; no ejecuta agentes.

## 7. Cambios de estado de las anclas (2026-12-17)

Pedido de deskops: el anclaje sirve para detectar mutaciones, así que el paso de un ancla entre
`intact`, `changed`, `reconnected` y `lost` es un evento. Cada `check_anchors` compara el estado
de cada ancla con el que dejó la verificación anterior (`<cache>/anchor_states.json`) y anota
cada cambio en `<cache>/anchor_events.jsonl` (`components/sldb/store/anchor_state_log.py`). Un ancla vista por
primera vez cuenta solo si no está `intact`. `events` lee ese registro como una cuarta fuente,
`anchors`, con tipo `sldb.anchor.<estado>`, sujeto el nombre del ancla y `data` `{seq, time,
anchor, ref, from, to}`; el cursor suma el campo `anchors` (un cursor anterior sin él empieza
desde 0). Vive en la caché como el log de señales del MCP: mirar las anclas no escribe ningún
documento seguido. Reubicar un ancla que se movió ya existía: queda `reconnected` y
`sldb anchors check --record` escribe la nueva ubicación.
