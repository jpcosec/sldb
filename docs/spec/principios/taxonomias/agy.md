# Taxonomía de principios fundantes de sldb (versión agy)

Fecha: 2026-11-27. Destilada a partir de `docs/spec/principios/metodologia.md`, `docs/spec/principios/futuro.md`, `contracts/identity.toml` y las cinco páginas de fichas en `docs/spec/principios/fichas/` (`palabras-de-jp-y-atomos.md`, `kimun.md`, `contratos-y-adr.md`, `propuestas-y-specs-viejos.md`, `capacidades.md`).

## Cómo leer este documento

- **Estructura**: 59 principios fundidos sin duplicados, ordenados en **6 clases** y **17 subclases**. Cada principio aparece en un solo lugar y está escrito en una sola frase.
- **Origen**: indica la fuente de mayor autoridad entre las fichas que lo sostienen (`JP textual`, `paráfrasis`, `contrato` o `agente`). Según la prueba 4 de `metodologia.md`, los marcados como `contrato` o `agente` son **candidatos** pendientes de confirmación por JP.
- **Estado hoy**:
  - `Se cumple hoy`: existe y opera así en el código actual.
  - `Parcial — tiene que ser`: existe solo una parte en el código actual y falta el resto.
  - `Tiene que ser`: todavía no se cumple en el código actual.
- **Contradicciones**: cuando dos fichas chocan de frente sobre un principio, no se eligió un lado; el choque está listado al final sin resolver.

---

## Clase 1. Qué es sldb y qué representa

### 1.1 Naturaleza del sistema y superficies

| ID | Principio | Fichas | Origen | Estado hoy |
|---|---|---|---|---|
| 1.1.1 | `sldb` representa cualquier artefacto con estructura derivable de forma determinista —texto, código o interfaces— como elementos direccionables, consultables y anclados a su origen, y no es una biblioteca ni un grafo de Markdown. | `J-072`, `J-066`, `C-001`, `P-001`, `P-002`, `P-003`, `K-007`, `K-063`, `K-142`, `CAP-001`, `CAP-006`, `CAP-056`, `CAP-061`, `CAP-062` | JP textual | Parcial — tiene que ser (hoy solo Markdown entra por el IR y se escribe; el código solo se lee como hechos o docs derivados) |
| 1.1.2 | El núcleo no distingue entre superficies escritas por humanos (autoradas) y superficies extraídas por máquinas (derivadas): ambas entran como árboles al mismo camino y pueden leerse y escribirse con la misma lógica. | `J-066`, `C-002`, `C-125`, `P-004`, `P-072`, `CAP-002`, `CAP-056`, `CAP-061` | JP textual | Tiene que ser (hoy `core/ir` solo nace desde Markdown y `code/` no escribe código) |
| 1.1.3 | La lógica del núcleo de `sldb` sigue la lógica del núcleo de `kimun` —no el estado actual de su código—, porque todo lo que se construye alrededor está pensado para envolverlo. | `J-047`, `C-134`, `C-144`, `P-070`, `P-071`, `K-136`, `K-140`, `K-141` | JP textual | Tiene que ser (el refactor actual ordena `sldb` antes de adoptar esa lógica) |
| 1.1.4 | Significado y superficie son dos proyecciones separadas y ancladas del mismo objeto, para que el texto no se reduzca a prosa opaca ni a un conversor de formatos. | `C-027`, `P-011`, `P-055`, `A-031`, `K-053`, `CAP-002` | contrato | Parcial — tiene que ser (existe `MeaningNode`/`SurfaceNode`, pero solo para Markdown y sin pruebas directas) |

### 1.2 Sustrato mínimo: árboles, nodos y relaciones

| ID | Principio | Fichas | Origen | Estado hoy |
|---|---|---|---|---|
| 1.2.1 | Las cosas no significan solas: la unidad del núcleo es el nodo direccionable y su valor viene de las relaciones tipadas que se declaran sobre él. | `K-118`, `K-003`, `K-054`, `K-102`, `C-135`, `J-048` | JP textual | Parcial — tiene que ser (existen aristas en `edge_index`, pero el centro actual es el documento tipado) |
| 1.2.2 | Toda fuente entra descompuesta como árbol estructurado —nunca como texto crudo— y lo que se sigue o se ancla puede existir a cualquier escala dentro de ese árbol. | `J-051`, `C-125`, `C-140`, `K-007`, `K-037`, `K-070`, `K-072`, `CAP-001`, `CAP-056` | paráfrasis | Parcial — tiene que ser (hay árboles para Markdown y tree-sitter para código, pero sin un sustrato común) |
| 1.2.3 | Un nodo puede contener otros nodos y propiedades, y tanto sus propiedades como los enlaces del texto y las propias relaciones son relaciones (y nodos) de primera clase dentro del grafo. | `J-048`, `J-051`, `J-052`, `K-059`, `K-120`, `C-135`, `C-136`, `C-140`, `C-141`, `C-142`, `CAP-009`, `CAP-038`, `CAP-040` | JP textual | Tiene que ser (hoy los enlaces viven en `links/`, las propiedades en payloads y las relaciones no admiten recursión) |
| 1.2.4 | Las formas de clasificar o agrupar nodos —clases, tipos, contextos, etiquetas o namespaces— son marcas sobre los nodos que permiten construir relaciones y conviven en varios ejes a la vez. | `K-115`, `K-127`, `K-067`, `CAP-046`, `CAP-047` | JP textual | Parcial — tiene que ser (modelos, etiquetas y namespaces existen, pero como mecanismos separados) |
| 1.2.5 | Los objetos y estructuras actuales de `sldb` no desaparecen al unificar el núcleo: se absorben expresándose mediante nodos, contenido y relaciones. | `J-052`, `C-143`, `K-116` | JP textual | Tiene que ser (pendiente de bajar al spec revisado y al código) |

### 1.3 Significado y contexto

| ID | Principio | Fichas | Origen | Estado hoy |
|---|---|---|---|---|
| 1.3.1 | No existen hechos ni símbolos universales: toda proposición y toda relación pertenecen a un contexto que fija su sentido y sus reglas algebraicas. | `K-002`, `K-004`, `K-066`, `K-067`, `K-146` | paráfrasis | Tiene que ser (hoy el store evalúa relaciones y reglas en un solo espacio sin álgebra por contexto) |
| 1.3.2 | El signo perceptible no es el símbolo: que dos cadenas de texto sean iguales nunca basta para identificar o fusionar dos símbolos. | `K-013`, `K-014`, `K-066`, `K-107` | paráfrasis | Tiene que ser (hoy muchas resoluciones y consultas todavía se apoyan en nombres y cadenas) |
| 1.3.3 | Un símbolo nace en el contexto de su fuente, y extender su alcance o declararlo equivalente a otro entre contextos exige curaduría explícita. | `K-005`, `K-006`, `K-015`, `K-106`, `C-151`, `CAP-046` | paráfrasis | Parcial — tiene que ser (hay equivalencias explícitas de etiquetas, pero hoy viven en caché descartable y no cubren símbolos generales) |

---

## Clase 2. Autoridad, fuentes y qué se guarda

### 2.1 Reparto de autoridad

| ID | Principio | Fichas | Origen | Estado hoy |
|---|---|---|---|---|
| 2.1.1 | La realidad vive en las fuentes externas —documentos y código del proyecto—, no en `sldb`, que solo observa, sintetiza y genera sin exigirles que dejen de ser archivos comunes. | `K-119`, `K-123`, `K-130`, `K-139`, `K-147`, `A-027`, `P-020`, `C-078` | JP textual | Parcial — tiene que ser (las fuentes viven en el repo, pero hoy rastrear un documento exige plantilla y frontmatter de `sldb`) |
| 2.1.2 | Cada pieza conserva la autoridad que corresponde a su origen: las declaraciones mandan sobre los índices y ningún producto derivado adquiere autoridad propia. | `K-029`, `K-030`, `K-032`, `K-043`, `K-044`, `K-083`, `C-146`, `C-173`, `C-182`, `C-191`, `P-036`, `P-088`, `CAP-016`, `CAP-032` | paráfrasis | Parcial — tiene que ser (`store.yaml` y la procedencia ya existen, pero aún hay datos autorados atrapados en cachés) |
| 2.1.3 | Todo lo reconstruible puede borrarse y recalcularse desde las fuentes y sus contratos sin perder conocimiento propio ni procedencia. | `K-032`, `K-043`, `K-080`, `K-084`, `A-015`, `C-068`, `C-080`, `C-182`, `C-195`, `CAP-016`, `CAP-021` | paráfrasis | Parcial — tiene que ser (`.sldb_cache/` se reconstruye casi entero, salvo padres y equivalencias de tags que hoy se pierden al borrarlo) |

### 2.2 Qué se guarda y pureza de lectura

| ID | Principio | Fichas | Origen | Estado hoy |
|---|---|---|---|---|
| 2.2.1 | No todo documento necesita seguirse por completo: por defecto el sistema sigue solo lo marcado o indexado mediante huellas y relaciones, y detecta cambios comparando huellas y no archivos bit a bit. | `J-070`, `K-031`, `K-080`, `K-081`, `K-087`, `K-120`, `K-128`, `K-027`, `C-127`, `P-014`, `CAP-010` | JP textual | Parcial — tiene que ser (el store guarda hashes sin copiar los archivos, pero hoy sigue cada documento rastreado de forma completa según su modelo) |
| 2.2.2 | Una lectura o consulta nunca modifica el store ni reconcilia el estado en silencio. | `C-081`, `C-163`, `A-024`, `P-090`, `CAP-058` | paráfrasis | Parcial — tiene que ser (`anchors check` y `read_store` cumplen esto, pero `open_store` aún puede migrar layout) |
| 2.2.3 | Toda huella canónica se calcula sobre los datos o identificadores canónicos y nunca sobre su representación de almacenamiento, compresión o sello de procedencia. | `K-077`, `K-132`, `C-176`, `CAP-010`, `CAP-032` | paráfrasis | Se cumple hoy (`hash_payload` usa JSON canónico y `document_content_hash` excluye el sello `sldb`) |

---

## Clase 3. Anclaje, verificación y transparencia

### 3.1 Anclaje y detección de mutaciones

| ID | Principio | Fichas | Origen | Estado hoy |
|---|---|---|---|---|
| 3.1.1 | Anclar es fundamentar un hecho detectado en su realidad externa guardando una huella verificable de lo que se vio, no simplemente apuntar a un destino con un alias. | `K-139`, `K-058`, `K-105`, `K-010`, `K-069`, `C-029`, `C-147`, `C-154`, `C-155`, `CAP-042`, `CAP-058`, `CAP-059` | JP textual | Se cumple hoy (anclas de código con fingerprints, anclas de documento pinneadas y evidencia en aristas) |
| 3.1.2 | Una huella (hash) sirve solo para detectar mutaciones y comprobar vigencia: no tiene significado propio, no determina equivalencia y no es la identidad de un nodo. | `K-016`, `K-036`, `K-050`, `K-060`, `K-099`, `K-100`, `K-103`, `C-141`, `P-089`, `CAP-010`, `CAP-057` | paráfrasis | Parcial — tiene que ser (las huellas detectan deriva hoy, pero el modelo de identidad separado del hash sigue sin cerrarse) |
| 3.1.3 | El formato superficial se distingue de la mutación de significado y del cambio de contrato, para no confundir reindentación ni cambios de esquema con datos dañados. | `C-156`, `C-066`, `C-067`, `C-168`, `CAP-010`, `CAP-017`, `CAP-057` | paráfrasis | Se cumple hoy (se distinguen `source_hash`, `content_hash`, `contract_mutation` y fingerprints normalizados por nodo en código) |
| 3.1.4 | Una fuente puede cambiar sin pasar por `sldb`, por lo que toda verificación sigue un único camino que detecta el cambio y lo revisa. | `C-126`, `C-065`, `K-049`, `K-130`, `CAP-017`, `CAP-042` | paráfrasis | Parcial — tiene que ser (`stores check` y `live_stale` ven ediciones externas, pero escritura y revisión externa aún no pasan por un mismo anillo) |
| 3.1.5 | Las referencias a código o a partes internas de un documento se resuelven por estructura o nombre estable y nunca por número de línea ni por posición frágil. | `J-057`, `C-167`, `A-012`, `P-023`, `CAP-056`, `CAP-058` | JP textual | Parcial — tiene que ser (el código ya se resuelve por nombre y los campos por sección de plantilla, pero los ítems de lista aún se direccionan por posición) |

### 3.2 Transparencia ante pérdidas, alertas y ambigüedad

| ID | Principio | Fichas | Origen | Estado hoy |
|---|---|---|---|---|
| 3.2.1 | Ninguna pérdida de soporte o anclaje roto se oculta ni se descarta en silencio: cuando la fuente muta o desaparece, la rotura se declara explícitamente. | `J-055`, `K-105`, `K-011`, `K-092`, `K-101`, `CAP-017`, `CAP-041`, `CAP-058`, `CAP-059` | JP textual | Se cumple hoy (`stores check`, `anchors check` y `edges unresolved` informan roturas y pérdidas) |
| 3.2.2 | El diagnóstico produce hechos objetivos y los clasifica por autoridad y política entre error (algo roto o que viola un contrato) y alerta (la fuente se movió respecto de lo registrado), sin que ninguna alerta sea jamás silenciosa. | `C-157`, `C-159`, `C-160`, `C-178`, `C-179`, `P-087`, `CAP-014` | paráfrasis | Se cumple hoy (`diagnose_store` produce hechos, `Finding` separa error y alerta por política y tiene prueba de no silencio) |
| 3.2.3 | Ausencia de dato no es dato, y cualquier ambigüedad, predicado incomprensible o capacidad ausente se informa como error o señal explícita en lugar de adivinar, elegir en silencio o simularla. | `A-001`, `A-006`, `A-007`, `A-012`, `A-018`, `C-039`, `P-024`, `P-088`, `CAP-012`, `CAP-035`, `CAP-037`, `CAP-067`, `CAP-070` | agente | Se cumple hoy (`field_set_drift`, `AmbiguousSelectionError`, `WherePredicateError`, modelos no disponibles y señales MCP) |
| 3.2.4 | Una contradicción dentro de un mismo contexto se marca como conflicto y exige desambiguación explícita, sin resolverse sola ni bloquear el resto del sistema. | `K-023`, `K-068`, `K-095`, `P-030`, `A-007` | paráfrasis | Parcial — tiene que ser (modelos rotos y conflictos de escritura no bloquean el store, pero no hay manejo de conflictos lógicos por contexto) |

### 3.3 Consistencia, justificación y límites

| ID | Principio | Fichas | Origen | Estado hoy |
|---|---|---|---|---|
| 3.3.1 | El store juzga consistencia entre hechos declarados y permite trazar toda respuesta hasta su justificación, pero no es oráculo de verdad ni autentica actores. | `P-067`, `K-019`, `K-071`, `C-184`, `CAP-037`, `CAP-043`, `CAP-048` | paráfrasis | Se cumple hoy (explicación cláusula a cláusula en reglas y `--where`, caminos explicados en grafo y sin autenticación propia) |
| 3.3.2 | Ningún motor, modelo de lenguaje ni métrica de semejanza o coocurrencia establece una verdad o una relación por sí solo: el LLM propone y archiva, pero no inventa ni promueve hechos en silencio. | `K-022`, `K-070`, `K-074`, `K-093`, `K-145`, `CAP-054`, `CAP-055` | paráfrasis | Se cumple hoy (corpus y emparejamiento solo rankean y proponen sin escribir relaciones al store) |
| 3.3.3 | La herramienta conoce sus límites: las regiones opacas o literales que no son dato operable se conservan intactas y se anclan por evidencia sin intentar interpretarlas ni compilarlas. | `K-045`, `A-025`, `CAP-003` | agente | Parcial — tiene que ser (los valores de campo se renderizan literales sin Jinja y existen huecos literales en segmentos, pero no hay manejo general de regiones opacas sobre cualquier árbol) |

---

## Clase 4. Comportamiento declarativo, modelos y reglas

### 4.1 Declarar con datos, no con código

| ID | Principio | Fichas | Origen | Estado hoy |
|---|---|---|---|---|
| 4.1.1 | Todo lo modelado —reglas, vistas, selectores, notaciones, máquinas de estado, estructura inicial del store y operaciones— se declara como datos dentro del store, y no como tablas sueltas ni código privado del consumidor. | `J-016`, `J-035`, `J-078`, `C-049`, `C-180`, `A-016`, `A-017`, `A-018`, `A-019`, `A-020`, `P-015`, `P-065`, `K-009`, `K-065`, `CAP-016`, `CAP-035`, `CAP-048`, `CAP-049`, `CAP-050` | JP textual | Parcial — tiene que ser (reglas, vistas, selectores, notaciones y `store.yaml` son datos; faltan máquinas de estado y operaciones como documentos) |
| 4.1.2 | Las instrucciones y declaraciones se tratan como datos en el mismo lenguaje de los objetos sobre los que operan (homoiconicidad), para que el sistema pueda inspeccionarse, auditarse y comprimir declaraciones repetitivas. | `J-049`, `K-035`, `K-117`, `K-131`, `K-155` | JP textual | Tiene que ser (hoy los modelos son clases Python compiladas y no formas de datos uniformes) |
| 4.1.3 | Un estándar o dominio (como una notación visual o un flujo) es una declaración de datos y nunca lógica condicional (`if` por estándar) dentro del motor, los resolvedores o las vistas. | `C-050`, `C-104`, `A-016`, `CAP-050`, `CAP-051` | contrato | Parcial — tiene que ser (el resolvedor lee `NotationDoc`, pero las notaciones builtin y `diagram_specs` todavía viven dentro de `sldb`) |

### 4.2 Invariantes, lenguaje único y derivación sin persistencia

| ID | Principio | Fichas | Origen | Estado hoy |
|---|---|---|---|---|
| 4.2.1 | Las invariantes que dependen de un solo documento pertenecen a su modelo; las que relacionan varios documentos o el estado del corpus pertenecen a reglas declaradas. | `C-026`, `C-091`, `C-166`, `C-206`, `CAP-006`, `CAP-048` | paráfrasis | Se cumple hoy (validadores por documento y `RuleDoc` para condiciones entre documentos) |
| 4.2.2 | Existe un único lenguaje de predicados y reglas en todo el sistema —estratificado y de mundo cerrado por store— para filtrar, seleccionar y validar sin inventar hechos y sin traducir al pasar a `kimun`. | `P-070`, `P-083`, `P-063`, `C-184`, `C-185`, `CAP-037`, `CAP-048` | paráfrasis | Se cumple hoy (lenguaje único de predicados en `find`, `select`, `rules` y `views`; los lenguajes anteriores fueron retirados) |
| 4.2.3 | Ningún hecho derivado —resultados de reglas, vistas, consultas o estado calculado de anclas— se persiste en el store: siempre se recalcula. | `A-016`, `P-068`, `C-165`, `C-181`, `C-182`, `C-207`, `K-096`, `CAP-048`, `CAP-049`, `CAP-059` | paráfrasis | Se cumple hoy (ni los findings de reglas ni `anchor_state` se escriben en los shards) |

### 4.3 Evolución y no duplicación

| ID | Principio | Fichas | Origen | Estado hoy |
|---|---|---|---|---|
| 4.3.1 | Lo que no calza en una clase o tipo se resuelve por especialización y no forzando la estructura ni saltando restricciones. | `K-025`, `K-085`, `P-069`, `C-149` | paráfrasis | Parcial — tiene que ser (los modelos admiten herencia en Python, pero no existe aún especialización flexible sobre árboles) |
| 4.3.2 | Una clase cambiada es otra clase: sus instancias siguen perteneciendo al contrato original hasta que se reclasifiquen de forma explícita. | `K-026`, `K-086`, `K-163` | paráfrasis | Tiene que ser (hoy editar un modelo cambia la clase en el lugar y marca `contract_mutation` sobre sus documentos) |
| 4.3.3 | Lo que puede derivarse automáticamente de una fuente no se duplica escribiéndolo a mano, y la autoaplicación del repositorio sirve de prueba viva del producto. | `K-122`, `C-007`, `C-011`, `P-039`, `P-040`, `CAP-061`, `CAP-062` | JP textual | Parcial — tiene que ser (`selfdoc` deriva código y CLI en `knowledge/`, pero aún conviven documentos manuales que duplican hechos derivables) |

---

## Clase 5. Operaciones, integridad y automatización

### 5.1 Ortogonalidad y direccionamiento

| ID | Principio | Fichas | Origen | Estado hoy |
|---|---|---|---|---|
| 5.1.1 | Las operaciones se ordenan ortogonalmente en crear, leer, cambiar y borrar sobre todo tipo de nodo y de arista, operaciones sobre el store entero, y una sola lógica de navegación por direcciones, aristas y predicados. | `J-003`, `J-010`, `P-063` | paráfrasis | Tiene que ser (hoy la CLI y la API mezclan ejes, niveles y verbos ad hoc) |
| 5.1.2 | Toda cosa se nombra mediante dos espacios de direcciones —estructural y semántico—, ambos bajo el espacio de nombres del store e independientes de dónde vive el archivo en disco. | `J-004`, `J-005`, `P-026`, `C-118`, `C-120`, `A-029`, `A-033`, `CAP-036`, `CAP-071` | paráfrasis | Parcial — tiene que ser (hay búsqueda física/semántica y `legacy`, pero conviven cuatro formatos sin gramática única) |
| 5.1.3 | Una arista puede terminar en cualquier dirección estructural —documento, sección o valor—, y no solamente en un documento entero. | `J-014`, `J-015`, `P-027`, `C-122` | JP textual | Tiene que ser (hoy casi todas las aristas del índice apuntan a documentos completos) |
| 5.1.4 | Las aristas estructurales derivadas del modelo son proyecciones de solo lectura —cambiarlas significa cambiar la fuente— y los análisis de grafo excluyen las relaciones derivadas por defecto salvo pedido explícito. | `C-095`, `C-150`, `P-034`, `CAP-008`, `CAP-038`, `CAP-043` | contrato | Se cumple hoy (la composición es de solo render y el análisis de grafo excluye aristas derivadas por defecto) |

### 5.2 Integridad de escritura y preservación de datos

| ID | Principio | Fichas | Origen | Estado hoy |
|---|---|---|---|---|
| 5.2.1 | Nunca se pierden datos salvo pedido explícito, y toda consecuencia de una operación queda explicitada. | `J-055`, `P-061`, `K-124`, `CAP-026` | JP textual | Parcial — tiene que ser (hay bloqueo ante reescritura con pérdida, pero falta auditar todas las operaciones contra esta regla) |
| 5.2.2 | Borrar un elemento con dependientes no borra en cascada ni se oculta: los dependientes quedan marcados como sin soporte, y borrarlos o purgarlos requiere pedido explícito o política declarada. | `J-055`, `P-061`, `K-124`, `K-109` | JP textual | Tiene que ser (`delete_document` todavía no marca dependientes sin soporte ni aplica políticas de purga) |
| 5.2.3 | Toda escritura múltiple se prevalida entera y se aplica de forma atómica (todo o nada) con posibilidad de revertirla, sin pisar conflictos ni tragar fallos de rollback. | `A-021`, `A-022`, `C-088`, `C-101`, `C-102`, `C-187`, `C-188`, `P-030`, `CAP-029`, `CAP-030`, `CAP-039`, `CAP-041` | paráfrasis | Parcial — tiene que ser (`apply_batch`, `transaction`, `rewrite_references` y `undo_batches` son atómicos, pero falta rechazar aristas inválidas antes de escribir en todas las rutas) |
| 5.2.4 | Toda escritura desde cualquier interfaz pasa por la operación completa con validación, reglas y sello de procedencia (quién, cuándo y con qué autoridad), nunca tocando el texto directo ni saltándose las reglas. | `C-124`, `C-074`, `C-092`, `C-171`, `C-172`, `C-175`, `A-006`, `A-026`, `P-022`, `P-029`, `CAP-026`, `CAP-032`, `CAP-033`, `CAP-038` | paráfrasis | Parcial — tiene que ser (existe el sello de procedencia y `on_write`, pero hoy `docs update` no corre todas las reglas) |

### 5.3 Reconciliación incremental y automatización por etapas

| ID | Principio | Fichas | Origen | Estado hoy |
|---|---|---|---|---|
| 5.3.1 | La detección de mutaciones y la reconciliación de dependencias son localizadas e incrementales —mediante un árbol de huellas (Merkle) que desciende solo por lo que cambió— sin recalcular lo independiente. | `J-080`, `K-012`, `K-049`, `K-076`, `K-091`, `C-064`, `C-130`, `A-034`, `CAP-010`, `CAP-011`, `CAP-048` | JP textual | Parcial — tiene que ser (existen cascada de hashes y conjuntos sucios en store y reglas, pero faltan árboles transversales y unificar el mecanismo) |
| 5.3.2 | La automatización se construye en etapas separadas y ordenadas —hooks y árbol de huellas, alertas, daemon de autopercepción, evaluadores y agentes— donde cada etapa funciona sin las siguientes y el daemon es siempre opcional. | `J-038`, `J-039`, `J-040`, `K-047`, `K-057`, `P-073`, `P-074` | paráfrasis | Tiene que ser (hoy solo existen hashes y alertas a pedido; no hay hooks completos ni daemon) |

---

## Clase 6. Fronteras, arquitectura y ecosistema

### 6.1 Producto genérico, autoaplicación y plugins

| ID | Principio | Fichas | Origen | Estado hoy |
|---|---|---|---|---|
| 6.1.1 | Todo mecanismo genérico de base de datos vive en `sldb`, mientras que el contenido de dominio, las notaciones concretas, los flujos de trabajo y los agentes (`deskops`, `specIR`, compilación de contexto) viven afuera como plugins. | `J-036`, `J-040`, `J-006`, `J-037`, `J-065`, `J-079`, `A-016`, `P-015`, `P-016`, `P-017`, `P-076`, `C-072`, `C-103`, `C-210` | JP textual | Parcial — tiene que ser (reglas y vistas son genéricas, pero las notaciones builtin siguen en `sldb` y falta definir el contrato de plugins) |
| 6.1.2 | Ningún paquete del producto puede nombrar rutas, modelos ni contenido específico de su propio repositorio, porque el contenido pertenece a la instancia y no a la biblioteca instalable. | `C-006`, `C-008`, `C-012`, `C-016`, `P-005`, `P-084`, `CAP-073`, `CAP-074` | contrato | Parcial — tiene que ser (`check_identity.py` protege los paquetes internos, pero quedan cruces en `cli/` y comandos del flujo propio como `inbox` y `bench`) |
| 6.1.3 | Lo que hoy vive suelto fuera de un mecanismo declarado de `sldb` entra a ese mecanismo sin convivir con él, y el sistema debe prever una forma de incorporar hacia adentro los mecanismos genéricos que nazcan en plugins. | `J-054`, `J-062`, `P-062`, `C-053` | JP textual | Tiene que ser (definir plugins y la promoción de mecanismos hacia adentro quedó para después del refactor) |

### 6.2 Anillos, puertas públicas y caras sin lógica

| ID | Principio | Fichas | Origen | Estado hoy |
|---|---|---|---|---|
| 6.2.1 | El código se organiza en anillos concéntricos que solo dependen hacia adentro y en unidades que absorben internamente sus propios cambios, para evitar ciclos, fugas de frontera y código sin uso. | `J-058`, `J-074`, `J-011`, `J-059`, `C-019`, `C-037`, `C-124`, `P-052`, `P-056`, `P-064`, `K-120`, `K-151` | JP textual | Tiene que ser (hoy 23 de 32 ejes forman un solo ciclo y el refactor por anillos está en pausa) |
| 6.2.2 | Cada unidad expone una única puerta pública: los consumidores y motores externos nunca raspan archivos internos de almacenamiento ni la representación interna del grafo. | `C-024`, `C-043`, `C-051`, `C-100`, `C-186`, `C-193`, `A-008`, `P-078`, `P-079`, `CAP-043`, `CAP-069`, `CAP-070` | contrato | Parcial — tiene que ser (`GraphBackend` encapsula networkx, pero 21 símbolos consumidos no están exportados y hay consumidores que bajan a `cli/` y `store/io`) |
| 6.2.3 | Las caras hacia afuera (CLI, HTTP, MCP y editores) son capas puras de transporte sobre una única tabla de operaciones: no inventan operaciones, no reimplementan lógica ni validación, y los permisos los fija el operador y nunca el llamador. | `J-016`, `J-011`, `J-064`, `C-024`, `C-032`, `C-055`, `C-108`, `C-109`, `C-110`, `C-111`, `C-112`, `C-114`, `C-197`, `C-198`, `P-031`, `P-059`, `P-064`, `P-065`, `P-077`, `CAP-069`, `CAP-070` | JP textual | Parcial — tiene que ser (`sldb mcp` y `sldb serve` delegan en `api` y MCP respeta `--level`, pero las cuatro caras aún divergen y faltan la taxonomía única, FastMCP y el contrato de editores) |
| 6.2.4 | La persistencia y el motor de grafo se aíslan detrás de puertas intercambiables e independientes del backend concreto (archivos, Postgres o `kimun`). | `J-068`, `J-021`, `J-075`, `C-128`, `C-129`, `P-071`, `P-072`, `K-098`, `CAP-043` | JP textual | Tiene que ser (hoy ~90 piezas leen y escriben archivos directo y `GraphBackend` solo cubre análisis sobre `EdgeIndex`) |
| 6.2.5 | El núcleo no consulta estado global oculto para decidir qué le está permitido: recibe su política o contexto de forma explícita. | `C-025`, `CAP-007` | contrato | Tiene que ser (reparación pendiente R1: hoy `core/renderer_engine` consulta la configuración global de `runtime`) |

### 6.3 Federación y autonomía entre stores

| ID | Principio | Fichas | Origen | Estado hoy |
|---|---|---|---|---|
| 6.3.1 | Cada store opera de forma autónoma incluso cuando un store enlazado o un modelo externo no está disponible o cambió de lugar. | `C-192`, `C-202`, `A-007`, `A-023`, `CAP-018`, `CAP-067` | contrato | Se cumple hoy (`stores build` informa links ausentes como alerta y el AST del store registra modelos no importables sin abortar) |
| 6.3.2 | Un modelo se define una sola vez en el store que lo posee y los demás stores lo heredan a través de enlaces explícitos y directos, sin transitividad oculta. | `C-069`, `C-121`, `C-201`, `J-014`, `J-015`, `J-028`, `CAP-018` | JP textual | Parcial — tiene que ser (`models inherit` y `alias:ref` directo funcionan, pero las referencias por ruta a través de un store enlazado aún fallan y el esquema de calificación por dueño está en tensión — ver Contradicción 11) |

---

## Lo que dejé fuera y por qué

### Fichas candidatas descartadas una por una (con su razón propia)

- **`K-064`**: es una nota de autoría editorial sobre el bloque P1–P15 de `kimun` («son del dueño; el resto del documento los despliega»), no un principio sustantivo de `sldb`; cada uno de esos principios ya se evalúa por separado (`K-065` a `K-078`).
- **`P-044`** (*«una puerta vacía es peor que ninguna»*): regla de calidad para scripts de verificación (CI/gates) que alerta contra bucles que devuelven `PASS` sin iterar; falla la prueba 1 (no define qué es `sldb`, aplica a cualquier proyecto) y la prueba 4 (inferencia de un agente).
- **`P-045`** (*«un rojo permanente en el integrador equivale a no tener puerta»*): regla de operación de CI sobre avisar frente a bloquear en un integrador; falla la prueba 1 (es gobierno de CI, no identidad de `sldb`) y la prueba 4 (agente).
- **`P-046`** (*«no se repara lo que no se puede verificar; la puerta se construye antes que la reparación»*): regla de secuencia para ejecutar refactors en el repositorio; falla la prueba 1 (método de refactor, no propiedad del sistema) y la prueba 4 (agente).
- **`P-047`** (*«el criterio de terminado de una fase es que la puerta rechace algo que antes pasaba»*): criterio de cierre de fases del plan de `propuesta/01-PROPUESTA.md` (además reemplazado); falla la prueba 1 (es gestión de plan) y la prueba 4 (agente).
- **`P-048`** (*«una regla de proceso que exige juicio no se puede bloquear; se queda, marcada como aspiracional»*): criterio sobre cómo escribir reglas humanas frente a reglas automatizables en el contrato del repo; falla la prueba 1 (no define el producto `sldb`) y la prueba 4 (agente).
- **`P-049`** (*«existencia como prueba / estándares sin mecanismo»*): nombre de un antipatrón de diagnóstico sobre documentos que declaran mecanismos inexistentes; falla la prueba 1 (es una observación de auditoría del repo, no un principio fundante del producto) y la prueba 4 (agente).
- **`P-050`** (*«una capacidad sin segundo caso es una hipótesis, no una propiedad — regla de variedad»*): regla heurística de ingeniería para evaluar abstracciones (como `BaseASTHandler` con una sola implementación); falla la prueba 1 (es método de diseño de software en general) y la prueba 4 (agente).

### Resto de fichas descartadas por categoría

1. **Mecanismos ligados a la implementación actual (fallan la prueba 2: no sobreviven a pasar de Python a Clojure ni de archivos a Postgres).**
   - *Lenguajes y librerías*: Clojure como lenguaje constitutivo (`K-034`, `J-050`), Pydantic/PyYAML/Jinja2/markdown-it/networkx/FastMCP/XState/tree-sitter/ULID (`C-030`, `C-057`, `C-071`, `C-097`, `C-110`, `K-113`, `K-135`, `P-077`, `CAP-001`, `CAP-005`, `CAP-056`, `CAP-065`, `CAP-066`), embeddings multilingües concretos (`K-055`, `K-078`).
   - *Almacenamiento local y git*: estructura `.sldb/` y `.sldb_cache/`, shards YAML, `store.yaml`, driver de merge git y `rebuild-index`, conflictos en índices y shards, `.gitignore`, migraciones sin `layout_version`, un store por repositorio git (`C-047`), descubrimiento por directorio envolvente y bloqueo de symlinks (`C-038`, `C-044`, `C-045`, `C-046`, `C-047`, `C-048`, `C-063`, `C-068`, `C-079`, `C-082`, `C-083`, `C-191`, `A-010`, `A-015`, `A-024`, `P-081`, `P-091`, `CAP-013`, `CAP-015`, `CAP-019`, `CAP-020`, `CAP-024`).
   - *Detalles mecánicos de formato y CLI*: `SpanRecorder`, frontmatter bajo clave `sldb`, sellado solo si hubo cambios, `Field(description=...)` obligatorio, sintaxis `doc:Model:name@sha256:`, `attributes` de `RelationDoc`, `write_journal.py`, definición única del flag `--format`, prueba de reescritura de templates (`C-073`, `C-164`, `C-176`, `C-177`, `C-183`, `C-196`, `P-035`, `A-009`, `A-013`, `A-026`, `CAP-003`, `CAP-030`, `CAP-032`).

2. **Hechos de implementación, fotos del estado actual y capacidades sin principio (describen cómo *es*, no cómo *tiene que ser*).**
   - Diagnósticos, conteos y deudas medidas: 1.368 de 1.551 docs, falta de segunda superficie autorada, nudo de 23 ejes, `ClickScanner` sin uso, 6 funciones de `cli/` usadas como librería, 21 símbolos sin `__all__`, estado de `kimun` sin release, duplicados internos del código (`C-003`, `C-004`, `C-015`, `C-016`, `C-017`, `C-020`, `C-021`, `C-022`, `C-031`, `C-032`, `C-033`, `C-034`, `C-035`, `C-036`, `C-040`, `C-041`, `C-059`, `C-061`, `C-084`, `C-107`, `C-199`, `C-200`, `C-201`, `C-211`, `C-213`, `K-148`, `K-153`, `K-159`, `P-013`, `P-025`, `P-053`, `P-058`, `P-078`, `P-080`, `CAP-063`).
   - Capacidades de CLI o tooling sin principio fundante propio: `inbox`, `bench`, `help`/`faq`/`example`, `legacy`, `explore`, `stores semantic-map` (`CAP-036`, `CAP-071`, `CAP-073`, `CAP-074`, `CAP-075`, y los 23 símbolos «Implementado y sin uso» de `capacidades.md`).

3. **Reglas de proceso, método de trabajo e higiene del repositorio (fallan la prueba 1: si cambian, `sldb` sigue siendo `sldb`).**
   - Auditoría del desk y verificación del repo: puerta que nunca falla (`P-043`), diagnosticador sin contexto (`P-051`), paridad antes que mejora (`P-075`), paridad por aceptación (`C-054`), chequeo ejecutable para afirmaciones del desk (`A-002`), distinguir propuesta y estado en docs de diseño (`A-003`), censo de importadores sobre AST (`A-004`), podar fricciones resueltas (`A-011`).
   - Estándares de ingeniería y estilo: límite de 80 o 100 líneas por archivo, prohibición de carpetas `compat`/legado, visualizabilidad del código, «un diagrama responde una pregunta», clean code, pruebas aisladas por unidad, worktrees, «tierra firme» (`C-042`, `C-056`, `C-058`, `C-060`, `A-032`, `J-069`, `K-001`, `K-075`, `K-121`, `K-126`, `K-134`, `P-057`, `P-060`).
   - Criterios del contrato del propio repositorio y autoridad documental interna: «una identidad que no rechaza nada no es identidad», clasificar directorios de primer nivel y declarar directorios ajenos (`C-009`, `C-010`, `C-013`, `C-014`, `P-038`, `P-041`), reglas internas de precedencia y cierre de `D0` entre documentos de `kimun` (`K-017`, `K-061`, `K-062`, `K-149`, `K-150`).

4. **Decisiones operativas, de calendario, de otros proyectos o ya reemplazadas.**
   - *Palabras y decisiones de JP sobre secuencia, alcance temporal y manejo de la sesión (no principios permanentes del producto)*: no empezar a implementar hasta revisar el modelo (`J-001`), orden modelo → ortogonalización → taxonomía/fastmcp (`J-002`), no ejecutar en esa etapa (`J-009`), devolver dirección única a borrador (`J-013`), revisar la taxonomía a fondo (`J-017`), pregunta abierta por falta de contexto sobre transiciones (`J-018`), arreglar spec antes de ADR (`J-019`), un ADR no lleva cosas sin probar (`J-020`), rechazar clivaje de P4 (`J-024`), diferir orden `AD04`/`DL03` (`J-025`), diferir vistas `H1`–`H8` (`J-026`), esperar para `0.2` (`J-027`), diferir hook de rutas trackeadas (`J-029`), descartar pregunta sobre AST intermedio/clases anidadas (`J-030`), `UIs/kbsurfaces` resuelto en `specIR` (`J-031`), volver al spec (`J-032`), lectura vieja de qué era «el spec» (`J-033`) reemplazada por spec de producto nuevo (`J-034`), seis clases de página de la wiki (`J-041`), tarea 0 mapear la wiki a SLDB (`J-042`: aplicación puntual de `4.1.1`/`4.3.3`), soltar subagentes para la wiki (`J-043`), usar el desk del repo (`J-044`), revisar `kimun` para borrar un tag (`J-045`: instrucción puntual cubierta por `1.1.3`), evaluar `kimun` como core (`J-046`), refactorizar `sldb` antes de pasar el kernel de `kimun` (`J-053`, `C-133`), diferir librería vs CLI para `specIR` (`J-060`, `J-061`), destilar principios del repo (`J-073`), diferir ancla a ejecución (`J-077`), retirar pregunta de nombres (`J-081`), consolidado de diferidos (`J-082`), releer 17 páginas tras el core conceptual (`J-083`), aprobar metodología (`J-084`), orden S→M→G (`K-053`), criterio de «listo» y wrapper Python de `kimun` (`K-136`, `K-137`, `K-141`), reparar consumidores al final (`C-018`), archivar `pron` (`C-100`), sacar notaciones builtin (`C-105`), cancelar retiro de `runtime/edges` (`A-005`, `C-204`), archivar rama `refactor-target` (`C-205`).
   - *Decisiones propias de otros repositorios o consumidores*: verbos de `deskops` (`J-063`, `P-069`), límites de `graph_ui` (`J-064`, `C-052`), servidor de `specIR` (`J-007`, `J-008`), división de roles en `workspaces.md` (`P-018`), `AnchorDoc` de `pron` (`C-161`, `C-170`), `AtomDoc` como antipatrón (`K-143`), autopoiesis/VSM en `kimun` (`K-056`).
   - *Propuestas en borrador, decisiones reemplazadas o preguntas abiertas aún sin cerrar*: «biblioteca de Markdown» (`P-006`), decisión histórica sobre `pron` como shell reemplazada por su archivo (`C-094`), borrador de extraer `store/` a librería genérica (`C-203`), composición determinista provisional de un borrador sin firma (`P-033`), primera tabla de anillos (`J-012`), hooks en vez de daemon (`J-023`), «`sldb` congelado» (`K-152`, `P-042`), lectura no confirmada del coordinador sobre `sldb` (`K-156`), y preguntas abiertas sin decisión (`K-018`, `K-020`, `K-051`, `K-161`, `K-164`, `C-005`, `C-106`, `C-115`, `C-117`, `C-131`, `C-153`, `C-208`, `C-209`, `P-082`).

---

## Contradicciones entre fichas que no pude ubicar (sin resolver)

Estas tensiones enfrentan fichas reales sin que corresponda resolverlas aquí:

1. **Qué identifica a un documento o nodo.**
   - *Posición A*: un id propio, opaco, acuñado al marcarlo y estable de por vida; la ruta o dirección solo nombra o ancla (`K-016`, `K-036`, `K-050`, `K-108`, `K-112`, `C-145`, `J-056`).
   - *Posición B*: la dirección estructural en el árbol de contención *es* su identidad (`C-119`), o bien una taxonomía de IDs estructurales y semánticos (`K-104`, luego retirada en `K-036`), o la hoja de una ruta semántica en el DAG (`P-032`), o `Modelo:nombre` como hoy en el código (`A-028`, `CAP-035`).
   - *Posición C*: la identidad del nodo es su contenido o el hash de su contenido (`K-042`, `K-103`, `K-153`).
   - *Posición D*: «dejemos de hablar de identidad porque confunde» y bastan dos niveles de monitoreo —hasta el archivo con git y dentro del archivo solo lo anclado (`K-129`, JP textual).

2. **Si el modelo es obligatorio o es una consecuencia opcional.**
   - *Posición A*: un documento no necesita modelo para existir; el modelo es consecuencia (una familia o subgrafo estable sobre el AST), no principio ni plantilla rígida (`J-048`, `J-051`, `C-125`, `C-137`, `C-140`, `K-008`, `K-073`).
   - *Posición B*: todo documento es instancia de una clase, no hay documentos sin clase, y la clase del modelo es la base obligatoria del sistema (`K-025`, `K-085`, `C-030`, `C-071`, `A-028`, `P-007`, `P-010`, `P-012`).

3. **Si la reversibilidad exacta (round-trip) es obligación central o deja de serlo.**
   - *Posición A*: los documentos deben ser reversibles a su superficie con ida y vuelta exacta sobre offsets de caracteres; sin render reversible la representación es solo un volcado (`C-001`, `C-028`, `C-076`, `C-113`, `P-002`, `P-003`, `P-029`, `CAP-005`), y un solo modelo produce lector y escritor (`K-157`).
   - *Posición B*: el modelo de anclaje (lectura) y el de generación (escritura) son distintos; la reversibilidad estricta «se va a romper» y deja de ser obligación, reemplazada por transparencia y detección de mutaciones (`K-024`, `K-028`, `K-046`, `K-048`, `K-073`, `K-088`, `C-152`).

4. **Qué pasa con las secciones o encabezados que el modelo no declara.**
   - *Posición A*: son ruido estructural y constituyen un error que bloquea en `lint`, `stores check` y escritura (`C-162`, `P-086`, `CAP-026`, `CAP-072`), con excepción opcional para modelos narrativos (`C-179`).
   - *Posición B*: no son error ni ruido: son azúcar que queda en el archivo y simplemente no entra al grafo; si importan, se especializa la clase (`C-149`, `K-087`, `K-089`).

5. **Reconexión de anclas cuando un destino se mueve o cambia de nombre.**
   - *Posición A*: ante una referencia rota de código, el sistema intenta reconectar y, si hay un único candidato, lo reporta como alerta `reconnected` (y `--record` lo graba); en documentos no hay reconexión (`C-158`, `C-163`, `CAP-058`).
   - *Posición B*: la reconexión nunca es automática: el sensor solo propone candidatos y la continuidad o el cierre siempre los declara un actor (`C-148`, `K-109`, `K-111`, `K-114`).

6. **Autoridad del humano frente a la verificación anclada.**
   - *Posición A*: cualquiera propone (selector, motor, LLM), pero «el humano tiene la autoridad máxima» (`K-097`).
   - *Posición B*: «Kimun no es un store de lo que dice un humano; lo que dice un humano puede estar mal», y registrar una afirmación humana no basta para establecerla (`K-145`, `K-022`).

7. **Dónde vive la verdad entre archivo, store, grafo y `specYaml`.**
   - *Posición A*: la realidad existe en las fuentes externas (documentos y código) y el store no se vuelve su fuente de verdad (`K-130`, `K-139`, `A-027`, `P-020`, `P-021`, `C-078`, `C-099`).
   - *Posición B*: documento, store y grafo son tres caras equivalentes de un mismo contrato, «ninguna es la original» y si no calzan falla el motor, no una de ellas (`P-007`, `P-008`, `P-009`, `P-010`).
   - *Posición C*: el pool de nodos es la única fuente de verdad (`K-040`), frente a «la autoridad se parte por clase» (`K-083`); y en documentos generados, la verdad son «los datos de la instancia» (`K-090`) frente a que todo lo generado por `sldb` son «materializaciones desde modelos» (`K-123`).
   - *Posición D*: `sldb` no debe competir con `specYaml` como fuente de verdad semántica (`C-075`), frente a que `sldb` posee la verdad semántica de los documentos trackeados (`C-193`).

8. **Si la persistencia nunca copia el contenido o también guarda documentos enteros.**
   - *Posición A*: el store nunca guarda una copia del contenido del ambiente; solo guarda punteros, marcas, huellas y relaciones para no volverse un «zapato chino» (`K-031`, `K-079`, `K-080`, `K-081`, `J-070`, `C-127`, `P-014`).
   - *Posición B*: la persistencia también debe ser capaz de guardar documentos enteros descompuestos por nodos, aunque no sea su primera función (`J-071`, `C-129`), o permitir contenido `inline` por caso (`K-132`, nota `C-12` de `kimun.md`).

9. **Hechos externos y ejecuciones: solo documentos escritos afuera frente a anclas sobre ejecuciones.**
   - *Posición A*: no hay proveedores computados ni ejecución de código dentro de vistas; cualquier hecho que `sldb` no deriva entra como un documento escrito en el store (`A-017`, `C-189`).
   - *Posición B*: algunos valores hasheados y anclas pueden venir de ejecutar algo (código o prompt) y anclar su resultado verificable (`J-067`, `K-010`, `K-052`, `K-072`, `C-132`).

10. **Papel del grafo y quién es su dueño.**
    - *Posición A*: `sldb` es dueño solo de la capa de texto con capacidades mínimas de grafo; el grafo y su razonamiento son de `kgdb` (`A-030`, `P-085`, `C-098`).
    - *Posición B*: `sldb` absorbe `kgdb` como proyección interna y núcleo con predicados, pero «nada de esto lo vuelve una base de datos de grafos» (`C-089`, `C-090`, `C-096`, `K-138`, `K-160`).
    - *Posición C*: un motor externo es dueño de todo el grafo (`J-022`, `J-068`, `P-071`) y el store mismo es una clase de grafos (`C-138`); además, en `kimun` chocan «un mismo pool de nodos» (`K-039`) contra «tres capas separadas donde el grafo es paquete aparte» (`K-079`, `K-082`).

11. **Identidad de los modelos entre stores federados.**
    - *Posición A*: existe un único nodo global por nombre de modelo compartido por todos los stores (`C-070`, `C-201`).
    - *Posición B*: cada modelo se califica con el store que lo posee, revirtiendo el vocabulario único entre stores (`J-014`, `J-015`, `P-027`, `C-121`).

12. **Dónde vive el pasado, el registro propio y los metadatos curados.**
    - *Posición A*: cada mutación produce una revisión en un registro propio o journal encadenado sin reescribir su historia (`K-033`, `K-041`, `C-093`, `A-014`).
    - *Posición B*: no hay journal; el pasado se le pregunta a git sobre los shards versionados (con el bloque `sldb` indicando el autor por versión) y «rehacer git» queda diferido (`A-015`, `C-077`, `C-085`, `C-086`, `C-174`, `P-019`, `K-125`, `K-133`), aunque volvió un registro persistente de lotes para deshacer entre procesos (`C-087`, `CAP-030`).
    - *Posición C*: en `kimun`, las declaraciones viven en código y el store es solo un índice derivado reconstruible (`K-125`), lo que choca con persistir IDs acuñados estables «en store, no caché» (`K-112`, `K-113`); y en `sldb` hoy los padres y equivalencias de tags autorados viven solo en `.sldb_cache/` (`palabras-de-jp-y-atomos.md` #15) aunque deberían estar versionados (`C-151`, `C-080`).

13. **Dos marcas con el mismo texto: un símbolo compartido frente a dos unidades distintas.**
    - *Posición A*: muchos signos iguales referencian un mismo nodo-símbolo en el grafo (`K-038`).
    - *Posición B*: dos marcas son siempre dos unidades distintas aunque el texto leído sea idéntico, y la misma proposición en dos fuentes son dos hechos en dos contextos (`K-006`, `K-107`, `K-110`).

14. **Aristas de código fuente dentro de la verdad semántica.**
    - *Posición A*: `sldb` no debe emitir aristas de dependencias de código fuente como parte de su verdad semántica exportada (`P-037`).
    - *Posición B*: el código entra como superficie derivada al mismo nivel que Markdown y la extracción de código emite hechos de relación hacia la capa de grafo de `sldb` (`C-001`, `C-002`, `C-212`, `CAP-056`, `CAP-061`).

15. **Definición de la persistencia y requisito de Postgres en local.**
    - *Posición A*: «nos falta definir persistencia» (`J-049`, `C-139`) y hoy no existen las puertas únicas de persistencia ni de grafo (`C-128`).
    - *Posición B*: sobre la puerta de persistencia y qué queda como caché, «eso ya está definido» (`J-076`, sin documento identificado), mientras sigue abierto si el uso local de un solo repositorio también exige Postgres o mantiene archivos (`J-068`, `J-075`, `J-085`).

16. **Eje de verdad en el grafo y tercer valor lógico (`D-G`).**
    - *Posición A*: verdad = anclado o derivado (sin categoría «propuesto»), separado del sentido (`K-021`, `K-094`, `K-144`, `K-162`).
    - *Posición B*: anclado/derivado expresa solo soporte y hace falta además un valor operacional `TRUE`/`FALSE`/`UNKNOWN` (`K-162`), mientras `sldb` hoy usa lógica bivaluada de mundo cerrado y retiró el tercer valor `incomplete` (`C-184`, `C-185`, `K-158`).

17. **Compatibilidad de identificadores `sldb://` frente a migración libre.**
    - *Posición A*: la compatibilidad con los identificadores actuales no restringe el diseño de la dirección única; lo que tenga que migrar, migra (`C-123`, `P-028`).
    - *Posición B*: el contrato `sldb_kgdb_semantic_export` y sus identificadores `sldb://...` están congelados para no romper a los lectores de archivos ya escritos (`C-194`).
