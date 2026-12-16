# ¿Es un enlace del texto una arista del grafo? Propuesta para JP

Estado: **decidida el 2026-12-14** por Claude con delegación explícita de JP ("dale, confío en tu criterio"): opción A, con los cinco puntos resueltos al final.

Base verificada contra `origin/main` (`fd810e895`): los archivos y líneas
citados existen y el problema se reproduce tal cual lo describe la tarea
`desk/tasks/task-decidir-si-un-enlace-del-texto-destino-es-una-arista-del-grafo-y-que-el-indice-lo-refleje.md`.

## Lo que ya está decidido (y lo que no)

No hay un documento de decisión en `docs/architecture/` sobre este tema. Sí
hay dos piezas en `docs/spec/` que dejan la pregunta a medias:

- `docs/spec/decisiones/el-kernel-sigue-la-logica-de-kimun.md:71` — tabla:
  «enlace-en-el-texto | Es una arista | Sí, una relación más | JP, 2026-11-26».
- `docs/spec/objetos/enlace-en-el-texto.md:87-99` — «Decidido: JP, 2026-11-26:
  un enlace del texto es una relación más. Queda por escribir cómo entra al
  índice», y enseguida «Abierto» con tres preguntas sin cerrar.

O sea: la esencia está decidida por JP (es una relación), pero **cómo** entra
al índice sigue abierto, y el propio objeto se contradice («es una arista» en
la tabla, «¿arista o mención?» en Abierto). Esta propuesta cierra ese cómo.
Lo que queda «Pendiente de JP» está marcado en §5.

## Hechos verificados hoy

1. **Quién lee los enlaces.** Solo el paquete `components/sldb/links/`:
   `parser.py:7-8` define las tres formas (`[[destino]]`, `[pred:: [[destino]]]`,
   `![[doc]]` vía el `!` capturado) y `parse_links` (`parser.py:18`) las
   devuelve como `ParsedLink{raw, target, kind, predicate, w5h1_type}`
   (`src/sldb/links/parsed_link.py:4-9`), fuera del código
   (`src/sldb/links/scan_text.py:64`, vía markdown-it). Lo consumen
   `docs recover/compose/batch`, el `/lint` de serve y `move`
   (`bases/sldb/cli/commands/links.py`, `links_all.py`, `docs_batch.py:10`,
   `src/sldb/cli/serve/lint_routes.py:18-19`). Ningún módulo de
   `components/sldb/store/edge_index/` ni de `components/sldb/edges/` importa
   `sldb.links` (verificado por grep; la única excepción ajena es
   `src/sldb/api/matching/explicit_atoms.py:16`, que busca `[[id]]` en átomos
   y tampoco produce aristas).
2. **Dónde se perdería al entrar.** La contribución de un documento al índice
   (`src/sldb/store/edge_index/doc_contribution.py:19`, `build_doc_edges`)
   arma nodo, secciones, etiquetas y referencias declaradas por el modelo
   (`_declared_edges`, `doc_contribution.py:49`); no lee el cuerpo del texto.
   Por eso `edges_from`/`edges_to` y toda consulta al grafo no ven ningún
   enlace escrito a mano.
3. **Cómo resuelven hoy los enlaces.** `resolve_link_target`
   (`src/sldb/links/resolver.py:50`) busca el nombre entre los documentos
   rastreados (`_tracked_documents`, `resolver.py:21`: dict nombre→ruta, el
   último homónimo gana en silencio) y luego como ruta. No interpreta
   `Model:name` ni `alias:Model:name`: un destino en store enlazado no se
   puede escribir hoy.
4. **Los tres vocabularios del tipo.** `predicates` del store (los que lee el
   parser; siete por defecto en `src/sldb/store/predicates.py:12`, eje
   `CUSTOM` si falta), `RelationTypeDoc` (el vocabulario que valida el
   índice; su campo `axis` ya dice «registered as an sldb predicate so prose
   links share the vocabulary», `src/sldb/models/relation_type_doc.py:59`)
   y los atributos del modelo (`__references__`/`__containment__`/
   `__compositions__`, que dan `references`/`contains`/`composes` en
   `declared_references.py:38` y siguientes). `implements` vive en los dos
   primeros a la vez.
5. **El índice ya tiene el patrón para esto.** Una referencia declarada cuyo
   destino depende de todo el índice se emite en el shard sin resolver
   (`declared_references.py`: `declared=…` + destino pendiente) y se apunta
   recién al componer (`declared_resolution.py:38`, `declared_with`, dentro
   de `resolve_edges_reporting`, `resolve.py:31`); lo que no resuelve va a
   `unresolved_references`, nunca como arista. Lo mismo hace una composición
   por path (`composition_targets.py:22`). Un enlace del texto encaja en ese
   patrón sin inventar mecanismo nuevo.
6. **Ejes y capas.** `links` y `store` son el mismo nivel (2, persistencia)
   en `contracts/layers.toml:46`; el eje `enlaces` (`layers.toml:979`) es una
   unidad hoja (`layers.toml:1611`: «punta: enlaces en el texto», la necesita
   1 solo). Que `edge_index` pase a leer de `links` no viola capas, pero sí
   hay que declararlo en el eje (ver §3, opción A).
7. **Versión del índice.** Los shards llevan `EDGE_INDEX_VERSION = "6"`
   (`src/sldb/store/edge_index/node_ids.py:14`); toda ingesta nueva de aristas
   subió esa versión antes (comentario en el mismo archivo).

## Las opciones

### A. Arista derivada del texto, con origen `text` — recomendada

Cada enlace del texto se vuelve una arista más del índice, derivada del
cuerpo (no autorada: no hay `RelationDoc`). El shard la emite sin resolver,
como las referencias declaradas, y se resuelve al componer el índice.

- **Pieza existente que lo cubre:** el patrón completo ya está en sldb —
  emisión en shard (`doc_contribution.py:19` + un contribuyente nuevo),
  resolución al componer (`resolve.py:31`, `declared_resolution.py:38`,
  `composition_targets.py:22`) y reporte aparte de lo no resuelto
  (`EdgeIndex.unresolved_references`, `edge_index.py`). En kimun (solo
  lectura) la misma idea aparece como «un enlace del texto es una relación
  más» (`docs/spec/decisiones/el-kernel-sigue-la-logica-de-kimun.md:21,71`) y
  las clases `link-edge`/`reference-edge` de su mapa de átomos. No hace
  falta estándar externo: `EdgeRecord` (`store/models/edge_record.py:10`)
  ya lleva `relation` + `metadata.origin` libre.
- **Mapeo propuesto** (esto es lo que firma JP, ver §5):
  - `[[destino]]` → `relation: "references"`, `metadata: {origin: "text", kind: "link", declared: "destino"}`.
  - `[predicado:: [[destino]]]` → `relation: "references"` con
    `metadata.predicate: "<predicado>"` y el eje del registro de predicados;
    **o** `relation: "<predicado>"` si el predicado tiene `RelationTypeDoc`
    (o es builtin). Las dos lecturas se discuten en §5.2.
  - `![[doc]]` / `![[doc#Sección]]` → `relation: "composes"`,
    `metadata: {origin: "text", kind: "transclusion", anchor: "Sección"}`:
    la transclusión ya es «componer por referencia» en el builtin
    (`builtin_relation_types.py:30`), con la diferencia de que aquí manda el
    texto y no un campo del modelo.
  - `[[doc#Sección]]` (plano) → apunta al nodo de sección cuando el ancla
    resuelve contra las secciones del documento destino; si no, al documento
    con `metadata.anchor` conservado. (El slug de sección es el `path` que
    ya usa `doc_structure.py:28-30`; `links/sections.py` parte el ancla por
    título humano: hay que mapear título→path al componer.)
- **Resolución al componer** (nunca en el shard: un shard no puede saber si
  el nombre es ambiguo): ruta relativa al documento que enlaza y a la raíz
  (vía `owners_by_path`, `resolve_context.py`), nombre rastreado único entre
  todos los modelos del store (nuevo índice nombre→nodos en
  `ResolveContext`, construido al componer). Homónimo → no es arista: va al
  reporte de no resueltos con motivo `ambiguous`, igual que
  `declared_resolution.py:87`. Sin destino → `missing_document`. Nunca a
  `problems` (eso es para aristas autoradas, `resolve.py:31-44`).
- **Archivos concretos:**
  - nuevo `components/sldb/store/edge_index/text_link_edges.py` (emite en el shard;
    registra en el eje `grafo`, `contracts/layers.toml:283`, y se anota la
    dependencia `grafo → enlaces` en `libs` o como el grafo hace con otras
    librerías — `check_layers.py`/`check_axes.py` tienen que seguir en PASS);
  - `doc_contribution.py:19` suma el contribuyente (y decide si aplica
    también a documentos especiales — §5.4);
  - `resolve.py:31` / `declared_resolution.py:38`: segunda pasada para
    `origin: "text"` (o mismo `_place` generalizado);
  - `unresolved_reference.py`: el `relation` literal hoy es
    `["references", "contains"]`; ampliarlo o crear el reporte de texto
    equivalente;
  - `node_ids.py:14`: `EDGE_INDEX_VERSION "6" → "7"` (los shards v6 no
    tienen estas aristas; sin subir, quedan stale silencioso);
  - `validation.py:31`: `text` entra en `_BUILTIN_ORIGINS` solo si el mapeo
    usa relaciones builtin (`references`/`composes` ya lo son,
    `builtin_relation_types.py:28-30`); si un predicado se vuelve
    `relation`, la validación exige su `RelationTypeDoc`, que es justo el
    puente de §5.2.
- **Qué se rompe:** nada en la superficie (mismos comandos, mismas salidas
  salvo más aristas). En los consumidores:
  - deskops (solo lectura): `lifecycle.py:319-328` lee `edges_from` y filtra
    con `is_lifecycle_edge`, así que las aristas de texto no se vuelven
    transiciones; `view.py:296-303` cuenta nodos por tipo, sin cambio. Lo
    único visible: más aristas en cualquier listado crudo del índice.
  - specIR (solo lectura): `impact.py` sigue solo los nombres de
    `data/relation_types.yaml`; un `[implements:: [[x]]]` en prosa pasaría a
    ser camino de impacto si `implements` está en esa lista y el mapeo usa
    el predicado como `relation` (§5.2). Con `relation: "references"`
    constante, impacto no cambia.
  - graph_ui (solo lectura): lee `load_edge_index` sin reconstruir
    (`frontends/mindmap/workspace_routes.py:640-643`,
    `frontends/workspace/serve.py:370-371`): el vecindario mostraría los
    enlaces del texto como aristas más, y el conteo total de aristas sube.
    Sin código nuevo en graph_ui si la etiqueta visible sale de `relation`;
    si se quiere distinguir origen, alcanza `metadata.origin`.
  - Costo de cómputo: el shard pasa a parsear el cuerpo de cada documento
    (hoy solo lee payload si el modelo declara referencias,
    `doc_contribution.py:52-62`). `scannable_text` corre markdown-it; es el
    costo principal de la opción y hay que medirlo sobre un store real antes
    de firmar el alcance.

### B. No son aristas: menciones que se resuelven al leer (statu quo, formalizado)

Se escribe la decisión negativa: el enlace vive en el cuerpo del documento,
lo resuelve `components/sldb/links/` al leer (`docs recover`, `docs compose`, `/lint`,
`move`) y el grafo no lo ve por diseño. La tarea se cierra documentando dónde
viven y quién los consume, sin tocar el índice.

- **Pieza existente que lo cubre:** todo lo actual (`links/parser.py`,
  `resolver.py`, `audit.py`, `composer.py`); estándar de referencia opcional:
  el modelo de anotación web (W3C Web Annotation) describe este caso como
  «anotación anclada en un selector de texto», que es lo que sldb ya usa para
  anclas de selección — útil como vocabulario para la procedencia en
  `docs recover`, sin adoptar su esquema en el índice.
- **Archivos concretos:** ninguno de código. Solo la decisión escrita y,
  si JP quiere, una superficie de lectura explícita (`docs links` ya lista
  enlaces resueltos) para que «dónde viven» sea una respuesta completa.
- **Qué se rompe:** nada. **Qué se pierde:** una consulta al grafo sigue sin
  poder responder «¿quién enlaza a X?», y hay dos verdades de relación
  (campos/`RelationDoc` en el índice, texto fuera) para siempre. Además
  contradice lo firmado el 2026-11-26 («es una relación más») salvo que JP
  lo reinterprete como «relación fuera del índice», que es exactamente lo
  que esta opción le pediría firmar de nuevo.
- **Costo:** el mínimo. Cero shards, cero versión de índice, cero impacto en
  deskops/specIR/graph_ui.

### C. Cada enlace se vuelve una arista autorada (`RelationDoc`)

Al escribir o indexar, cada enlace del texto se materializa como un documento
`RelationDoc`, que el índice ya sabe resolver y validar como arista autorada
(`resolve.py:37-44`: hereda condición y eje de su tipo, genera reversa si el
tipo es `undirected`, reporta extremos colgantes).

- **Pieza existente que lo cubre:** el camino autorado completo de sldb
  (`RelationDoc`, `edges_holding`, efectos de transición en
  `docs/architecture/edges.md`). En kimun (solo lectura) equivaldría a
  tratar el sensor de texto como declaración: posible, pero es la lectura
  contraria a «la declaración manda y lo reconstruible no tiene autoridad».
- **Archivos concretos:** escritura/mantenimiento de `RelationDoc` por enlace
  desde los caminos de escritura de documentos y de `move`/renombre, más su
  baja cuando el enlace desaparece del texto. Es el camino con más piezas:
  hay que mantener sincronizadas dos fuentes de verdad (el signo en el texto
  y el documento que lo declara).
- **Qué se rompe:** el riesgo mayor de los tres. Un `[moves_to:: [[State:x]]]`
  en prosa podría heredar condición/efectos de un tipo de máquina de estados
  y disputar transiciones reales; `edges rewrite` y `move` tendrían que
  tocar documentos que el usuario no escribió; un documento de texto pasa a
  generar documentos. deskops/specIR verían estos enlaces como aristas
  autoradas indistinguibles de las declaradas a mano, con sus efectos.
- **Costo:** el mayor de los tres, y permanente (sincronización en cada
  escritura).

## Recomendación

**Opción A**, con el mapeo mínimo (`references`/`composes` constantes,
predicado en `metadata`): es la única que cumple lo ya firmado por JP sin
pedirle que lo revoque, reusa el patrón de resolución que el índice ya tiene
para referencias declaradas y composición, y no rompe a ningún consumidor
porque las aristas nuevas llevan `origin: "text"` distinguible. La B es
defendible si JP prefiere un grafo chico y rápido sobre uno completo; la C
no la recomiendo en ningún caso: duplica la fuente de verdad y deja que la
prosa dispare transiciones.

## Pendiente de JP

1. **Afirmativa o negativa.** ¿Los enlaces del texto entran al índice como
   aristas derivadas (A), quedan fuera por decisión escrita (B), o se
   materializan como autoradas (C)?
2. **El predicado.** Si A: ¿`[implements:: [[x]]]` es
   `relation: "references"` + `metadata.predicate`, o `relation: "implements"`
   exigiendo su `RelationTypeDoc`trackeado (y qué pasa con predicados sin
   tipo: `CUSTOM` hoy)? Esto decide también si se unifican los vocabularios
   de §Hechos.4 o conviven con el puente de `RelationTypeDoc.axis`.
3. **La transclusión.** ¿`![[doc]]` es `composes` (misma relación que una
   composición declarada por el modelo, distinguida por `origin`), o una
   relación propia (p. ej. `transcludes`, builtin nuevo con alta en
   `builtin_relation_types`)?
4. **Alcance del escaneo.** ¿Se escanea el cuerpo de todo documento, también
   el de los especiales (`RelationDoc`, `RelationTypeDoc`, anclas, que hoy se
   saltan las referencias declaradas, `doc_contribution.py:52-57`)? ¿Y qué
   pasa con el destino en store enlazado (`alias:doc`), que hoy el parser no
   puede expresar?
5. **Lo no resuelto.** ¿Motivo aparte en `unresolved_references` (recomendado,
   como las declaradas) o en el reporte de enlaces de `/lint` solamente?

Con A aprobada y estos cinco puntos, el criterio de cierre de la tarea es el
de su `Done When`: `edges-of` (o `edges_from`) devuelve un enlace escrito a
mano en el texto, y `test/components/sldb/store/test_edges_follow_the_contract.py` suma el
caso análogo al que ya prueba para referencias declaradas.

## Fuentes

`components/sldb/links/` (`parser.py:7-25`, `resolver.py:21,50`, `scan_text.py`);
`components/sldb/store/edge_index/` (`doc_contribution.py:19,49`, `resolve.py:31`,
`declared_resolution.py:38`, `composition_targets.py:22`,
`node_ids.py:14`, `validation.py:31`, `resolve_context.py`);
`src/sldb/store/predicates.py:12`; `src/sldb/models/relation_type_doc.py:59`;
`src/sldb/models/builtin_relation_types.py:17-30`;
`src/sldb/store/models/edge_record.py:10`; `contracts/layers.toml:46,283,979,1611`;
`docs/spec/objetos/enlace-en-el-texto.md:87-99`;
`docs/spec/decisiones/el-kernel-sigue-la-logica-de-kimun.md:21,71`;
`docs/architecture/edges.md`;
`test/components/sldb/store/test_edges_follow_the_contract.py`;
consumidores en solo lectura: `deskops/deskops/lifecycle.py:319-328`,
`deskops/deskops/cli/commands/view.py:296-303`,
`specir/src/specir/impact.py`, `UIs/graph_ui/frontends/mindmap/workspace_routes.py:640-643`.

## Decisión (2026-12-14)

Delegada por JP. **Opción A**: cada enlace del texto es una arista derivada del cuerpo, con `origin: "text"`, emitida en el shard y resuelta al componer el índice, como las referencias declaradas.

1. Afirmativa: **A**.
2. El predicado: `[pred:: [[x]]]` es `relation: "references"` con `metadata.predicate = "pred"`; no exige `RelationTypeDoc`. Los vocabularios no se unifican en este corte.
3. La transclusión `![[doc]]` es `composes`, distinguida de la composición declarada por `origin: "text"`; no se agrega una relación nueva.
4. Alcance del escaneo: el cuerpo de todo documento salvo los especiales que ya se saltan las referencias declaradas (`RelationDoc`, `RelationTypeDoc`, anclas; `doc_contribution.py`). Un destino en otro store (`alias:doc`) queda fuera de este corte: el parser no lo expresa y se reporta como no resuelto.
5. Lo no resuelto va con motivo propio en `EdgeIndex.unresolved_references`, como las referencias declaradas.

Cierre: el `Done When` de la tarea (`edges-of` devuelve un enlace escrito a mano y `test/components/sldb/store/test_edges_follow_the_contract.py` suma el caso).

## Enlaces Markdown `[texto](ruta)` (2026-12-14)

**Decisión: no son aristas de sldb.** Un enlace Markdown estándar (`[texto](../x.md)`) es navegación entre archivos propia de Markdown, no el signo de enlace de sldb: lo escriben también documentos no rastreados y puede apuntar a directorios, a archivos fuera del store, a URLs, a anclas o a imágenes. El parser de los enlaces del texto (`components/sldb/links/parser.py`) solo reconoce `[[destino]]`, `[predicado:: [[destino]]]` y `![[doc]]`, y solo esos entran al índice como aristas derivadas (`origin: "text"`, arriba); ni el índice ni `/edges/referrers` cuentan los enlaces Markdown.

Su mantenimiento no necesita el índice: `move` ya reescribe los `[texto](ruta)` al mover el archivo al que apuntan (`components/sldb/stores/documents/move_path_links.py`). Convertirlos en aristas obligaría a decidir en cada rebuild qué destinos Markdown nombran a un documento rastreado —filtrar los demás o reportarlos como no resueltos— y a subir la versión del índice para todos los stores, a cambio de duplicar una navegación que el sistema de archivos ya resuelve. Quien quiere una relación de sldb escribe `[[destino]]`.

Esto queda así registrado como decisión; si alguna vez se quiere lo contrario, hace falta una tarea propia que defina el filtro de destinos rastreados, el tipo de arista y el tratamiento en `referrers`/`rewrite`, no una ampliación del escaneo de `[[…]]`.
