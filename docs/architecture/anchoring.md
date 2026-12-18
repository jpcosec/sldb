# Anclaje

Documento de autoridad de sldb sobre qué es anclar, sus vías, sus reglas y la distinción entre
error y alerta. Las reglas de las secciones 3 y 4 son decisiones del dueño y no se rediscuten;
el diseño técnico que las implementa está en [code-anchoring.md](code-anchoring.md).

## 1. Definición

**Anclar es fundamentar una afirmación en su fuente**: «esto lo digo porque está dicho allá».
Un anclaje une lo que se afirma con el lugar exacto que lo respalda, y **guarda lo que vio**
de esa fuente. Por eso detecta mutaciones: cuando la fuente cambia, lo guardado y lo actual
dejan de coincidir, y el anclaje lo sabe.

Un anclaje que solo resuelve (encuentra a qué apunta) sin guardar lo que vio no verifica nada:
puede decir dónde está su fuente, pero no si sigue diciendo lo mismo.

Esta es la definición de sldb. El `AnchorDoc` de pron la usa con otro sentido, el de **alias**:
una palabra del léxico y lo que nombra (`pron.models:AnchorDoc`). Un alias resuelve; no
fundamenta ni guarda lo que vio.

## 2. Las vías

1. **AnchorDoc**: un documento cuyo `ref` apunta a algo del store (un modelo, un campo, un
   documento, una relación; sldb lo resuelve en `components/sldb/store/edge_index/anchor_targets.py`).
   Hoy resuelve, pero no verifica: no guarda lo que vio.
2. **Código, con tree-sitter**: un anclaje a un símbolo de código, `code:<ruta>::<qualified_name>`,
   resuelto por nombre y no por línea, que guarda un fingerprint de cada nodo que vio
   (`CodeAnchorDoc`, `sldb anchors record|check`); su diseño está en
   [code-anchoring.md](code-anchoring.md).
3. **Documento, con hash de contrato** (GO07): un campo que el modelo declara en
   `__doc_anchors__`, o un elemento `doc:` del `from:` de la provenance, guarda
   `doc:Model:name@sha256:<hash>` con el hash de contrato que vio del destino (sección 6).

## 3. Reglas del anclaje (decisión del dueño, 2026-10-19)

1. **Docstring y cuerpo son nodos distintos.** El anclaje guarda un fingerprint de cada uno por
   separado: el texto normalizado del nodo, no el hash del archivo. Los dos cuentan como
   mutación, pero el anclaje distingue cuál cambió: la docstring, el cuerpo o ambos (y la
   firma, si conviene).
2. **`changed` no es un error, es una alerta** (sección 4). La fuente se movió respecto de lo
   anclado; el estado es válido, pero hay que mirarlo.
3. **Una referencia rota se intenta reconectar.** Si el símbolo ya no está en su
   `qualified_name`, se busca dónde quedó, con la heurística de renombre de selfdoc adaptada
   a los fingerprints por nodo. Si se encuentra, se reporta «reconnected: de X a Y» y queda
   registrado; si no, se reporta «lost». Los dos casos son alertas explícitas, nunca
   silenciosas.

## 4. Error y alerta, en todo sldb (decisión del dueño, 2026-10-19)

- Un **error** es algo roto o que viola un contrato: no parsea, el store está corrupto, un
  documento es inválido, falta un archivo requerido, un modelo no importa.
- Una **alerta** es que la fuente se movió respecto de lo registrado: un anclaje cambió, un
  hash quedó atrás, un documento generado está viejo. El estado es válido, pero hay que
  mirarlo.

Reglas de salida:
- Una alerta no hace fallar el comando: si solo hay alertas, el exit code es 0.
- Una alerta **jamás es silenciosa**. Aparece en la salida de texto; con `--envelope`, en
  `warnings`; en el CI, como annotation; y en el resumen final, con su conteo.
- Un error sí hace fallar el comando.

La regla vale para todo sldb, no solo para los anclajes. Hoy varios comandos tratan un
movimiento de fuente como error (por ejemplo, `stores check` da FAIL por un hash atrasado).
La auditoría de cada caso y su reclasificación propuesta están en
[code-anchoring.md, sección 10](code-anchoring.md).

## 5. Decisiones del dueño sobre la implementación (2026-10-20)

1. **sldb tiene su propio modelo de anclaje.** Lleva la `ref`, un fingerprint por nodo
   (firma, docstring y cuerpo), el estado y la provenance. El `AnchorDoc` de pron sigue
   siendo un alias de léxico y **no se toca**: si algo quiere verificar, va al modelo de sldb.
2. **En `lint`, una ruta citada que ya no existe es la alerta `lost`**: exit 0 y siempre
   visible. El ruido estructural (headings que el modelo no declara) **sigue siendo error**,
   en `lint` y en `stores check`.
3. **`anchors check` solo lee.** `anchors check --record` es el único que escribe, y lo que
   registra son las reconexiones.

Regla general: el envelope lleva las alertas en `warnings` (antes era `[]` fijo) y
`--format json` no las omite. Una alerta nunca es silenciosa. La reclasificación de la
auditoría ([code-anchoring.md, sección 10](code-anchoring.md)) queda aprobada.

## 6. Anclas a documentos (GO07)

Un ancla a un documento es el **valor de un campo**: `doc:` y la dirección del destino,
`doc:st/Model/name` (la forma vieja `doc:Model:name` se lee igual hasta AD09), o pinneada,
`doc:Model:name@sha256:<hash>`, donde `<hash>` son 64 caracteres hexadecimales: el hash de
contrato del destino que el ancla vio ([rules-language.md §5](rules-language.md)). Se
persiste en el propio documento, en el texto del campo; nada aparte.

**Dónde.** En los campos que el modelo declara en el atributo de clase `__doc_anchors__`
(lista de nombres de campos `str` o `list[str]`, opcionales o no) y en cada elemento de
`from:` de la provenance que empieza por `doc:`. Un elemento de `from:` que no empieza por
`doc:` (`code:...`, otros) no es un ancla de documento y no se toca.

```python
class Review(StructuredNLDoc):
    __doc_anchors__ = ["subject"]
    subject: str = Field(default="", description="The reviewed document.")
    verdict: str = Field(default="", description="accepted or rejected.")
```

**Validación (principio del dueño).** La forma de un valor es una invariante de un documento:
la validan los validadores pydantic (`sldb.models.doc_anchor_value`; el modelo base para los
campos `__doc_anchors__`, `Provenance` para `from:`). Un campo `__doc_anchors__` solo admite
vacío/null o la forma de arriba; cualquier otro texto, un `@sha256:` vacío o un hash que no son
64 hex es `ValidationError` al escribir. La definición del modelo se valida al cargarla
(`resolve_model_ref`, como `__indexed__`) con `SLDBModelError`: un nombre de `__doc_anchors__`
que no es un campo o no es `str`/`list[str]`, o cualquier campo cuyo nombre termina en el
sufijo reservado `__anchor_state`. Lo que depende de otro documento (que exista, su hash, el
estado) no es validación: es el pinneado y `anchors check`.

**Pinneado.** `save_document_payload` completa un valor sin `@sha256` con el hash de contrato
actual del destino, en los campos `__doc_anchors__` y en el `from:` del bloque `sldb`. Si el
destino no está trackeado, el valor se guarda sin hash. Un valor ya pinneado no se repinnea: el
hash es lo que el ancla vio. `create_document` no pinnea: la siguiente escritura lo hace.

**Hash del destino.** `contract_hash(clase del destino, field_hashes del destino)`, con los
`field_hashes` que el índice guarda (GO04) y la clase resuelta como para
`contract_signature` (`model_type_of`). Si la clase del destino no se puede cargar, rige la
regla de `__contract__` ausente: entran todas las claves de `field_hashes`, al pinnear y al
comparar. Un `__contract__` declarado vacío no da hash: el ancla queda `changed` (o se guarda
sin hash).

**Estados** (el vocabulario de `AnchorState`): `intact` (el hash visto es el actual),
`changed` (distinto), `lost` (el destino no está trackeado, o el ancla no tiene hash, aunque el
destino se haya creado después: la siguiente escritura del contenedor la pinnea). `changed` y
`lost` son **alertas**, nunca error. **No hay `reconnected`** para documentos: un destino
renombrado o borrado queda `lost` hasta que alguien reescriba el ancla.

**Aristas.** Cada valor no vacío de un campo `__doc_anchors__` genera una arista `references`
con el nombre del campo hacia `Model:name` (sin el sufijo), con `declared` = el valor escrito;
así `^subject` existe en el grafo. Un destino inexistente no genera arista (queda como
referencia no resuelta, como cualquier `__references__`). `from:` no genera aristas.

**`anchor_state` en el lenguaje.** Al componer el índice (`compose_edge_index`), sobre copias
de los nodos, la facet `payload` de cada documento gana `<campo>__anchor_state` por cada campo
`__doc_anchors__` presente en su payload: escalar para `str`, lista alineada por índice para
`list[str]` (un elemento vacío vale `null`). Un campo `null` o ausente no tiene la clave. La
entrada se calcula al leer y **nunca se escribe al shard**: editar el destino no invalida al
contenedor y `EDGE_INDEX_VERSION` sigue en 5. El lenguaje la expone como `anchor_state` al
atravesar el campo (GO05), también en sentido inverso:

```
any(^subject: anchor_state = "intact" and verdict = "accepted")
```

se cumple sobre una Task si alguna Review la tiene como `subject`, pinneada e intacta, con
veredicto `accepted`.

**`anchors check`.** `sldb.api.check_doc_anchors(store, pythonpath=None) -> list[Finding]`:
un `Finding` de nivel `alert` por ancla no intacta de los documentos del store; códigos
`anchors/doc_changed` y `anchors/doc_lost` (campos `__doc_anchors__`),
`anchors/provenance_changed` y `anchors/provenance_lost` (elementos de `from:`); `subject` es
el `Model:name` del contenedor, `what` nombra el campo (o `from`), el destino y el estado, y
`document` es la ruta del contenedor relativa a la raíz. `sldb anchors check` los agrega a sus
alertas (`doc_anchors` en la salida JSON); el exit code no cambia por ellos. El cableado en
`stores check` es de GO08.

## 7. Memoria y tiempo de `anchors check`

Medido el 2026-12-15 en un store de 1,6 GB: dos procesos llegaron a 7–8 GB de RSS y más de
una hora. Qué se acumulaba:

1. `check_anchors` cargaba **todos** los documentos de **todos** los modelos
   (`load_runtime_documents`) y la caché runtime los retenía durante todo el proceso.
2. `check_doc_anchors` componía el edge index completo y lo retenía en las cachés globales
   de composición, con el payload de cada documento.
3. Por cada ancla de código se escaneaba su archivo **dos veces** (`symbols_of` y
   `symbol_of`); por cada ancla de texto se releía el archivo y se recalculaban las
   secciones; y por cada símbolo perdido se escaneaba **todo el proyecto**
   (`scan_tree`), reteniendo sus facts.

El arreglo (`anchor_stream`, `anchor_groups`, `anchor_group_check`, `check_doc_anchors`):
los documentos se extraen uno a uno sin pasar por la caché runtime; las anclas se agrupan
por archivo fuente (un solo parseo por archivo, liberado al terminar su grupo, y las
secciones de un texto se calculan una vez); el escaneo del proyecto para reconectar corre
archivo por archivo, conserva solo facts compactos, una sola vez por raíz y solo si un
ancla perdida lo necesita; y las anclas a documentos se resuelven modelo por modelo desde
las entradas del índice y los `field_hashes` del shard, sin componer el índice. El pico
queda acotado por el proceso base más la mayor fuente individual y un documento, no por
el número de anclas ni por el tamaño del store.

Medición con corpus sintético (subproceso; `tracemalloc` y `ru_maxrss`), antes y después
con el archivo fuente creciendo con el número de anclas (1 ancla de código + 1 de texto por
función/sección):

| anclas | antes | después |
|---|---|---|
| 40 (fuente 128 KB) | 7,3 s · RSS 92 MB · tracemalloc 33 MB | — |
| 160 (fuente 512 KB) | 66 s · RSS 119 MB · tracemalloc 46 MB | 4,1 s · RSS 107 MB |
| 640 (fuente 2 MB) | inviable (reparseo por ancla) | 9,9 s · RSS 161 MB |

La guardia (`test_anchors_memory.py`) fija las fuentes (40 símbolos + 40 secciones) y
multiplica las anclas por 4 (80 → 320, con `claim` de 30 KB): pico `tracemalloc`
38,8 → 40,1 MB, RSS 103,6 → 103,6 MB, tiempo 3,7 → 4,6 s. El pico no crece con el número
de anclas; el único crecimiento residual al escalar el corpus es el de la fuente individual
más grande, parseada una vez.

## 7. Anotaciones (AnnotationDoc)

Una anotación no fundamenta una afirmación (no es un anclaje): es una nota de alguien sobre un
documento. `AnnotationDoc` (`sldb.models.annotation_doc`) sigue W3C Web Annotation: `target`
(export id `Model:name` de cualquier documento, un campo declarado en `__references__`, así que
el grafo ve la arista `AnnotationDoc → target`), un selector opcional (`selector_field`, el
nombre de un campo, o `selector_exact`, un `TextQuoteSelector.exact`; nunca los dos), `body`
(Markdown), `creator`, `created`, `motivation` (las motivaciones del estándar) y `status`
(`open` o `resolved`).

- Invariantes de un documento (un solo selector, `created` ISO 8601, motivación del estándar)
  son validadores del modelo. Que el destino exista es una invariante entre documentos: la
  comprueba `sldb.api.create_annotation` con `resolve_target`, la misma resolución de
  `referrers`; un destino inexistente es `SLDBDocumentTargetError` y no se escribe nada.
- `sldb.api.create_annotation(store, target, fields)` y `list_annotations(store, target)`
  (las anotaciones de un destino son sus `referrers` por el campo `target`).
- `sldb serve`: `POST /annotations` `{target, body, creator, [title, selector_field,
  selector_exact, motivation, status, created, name]}` responde `{ok, id, version}` (404 si el
  destino no existe, 422 si la anotación es inválida); `GET /annotations?target=<Model:name>`
  responde `{target, annotations: [{id, name, ...campos}]}`, de la más vieja a la más nueva.
  Las dos rutas están en `GET /api-doc`.
