# Taxonomía de principios de sldb (versión de Claude)

Escrita el 2026-11-27 sobre las fichas de `../fichas/`, `../futuro.md`, `../metodologia.md` y
`contracts/identity.toml`. Es una de tres versiones independientes. No decide nada: ordena.
Todo sigue siendo candidato hasta que JP lo apruebe (paso 9 del método).

## Cómo leerla

- Cada principio está en un solo lugar y en una frase. Los duplicados están fundidos: la lista de
  fichas junta todas las que dicen lo mismo.
- **Origen**: la fuente más fuerte entre las fichas que lo sostienen.
  - *JP textual*: palabras de JP registradas como tales (J- textual, citas «» de kimun).
  - *paráfrasis*: un agente cuenta lo que JP dijo o decidió, sin sus palabras.
  - *contrato*: `contracts/`, `AGENTS.md`, ADR aceptados o documentos de autoridad del repo.
  - *agente*: inferencia de un agente, de un concilio o de un documento sin autor.
- **Hoy**: *se cumple* (el código lo hace, según las fichas CAP- o los contratos), *en parte*,
  *tiene que ser* (está dicho y no existe) o *en disputa* (hay fichas que dicen lo contrario; ver
  la lista de contradicciones al final).
- Los ids de kimun `C-01`…`C-12` son contradicciones de `fichas/kimun.md`; los `X-01`…`X-22` son las
  de `fichas/contratos-y-adr.md`; «prop. n» es la contradicción n de
  `fichas/propuestas-y-specs-viejos.md`. No confundir `C-01` (kimun) con `C-001` (contratos).

## Mapa de clases

- **A. Qué es sldb**: objeto y función; lo que no es.
- **B. Fuentes y autoridad**: la realidad está afuera; lo derivado no manda; cada cosa con su autoridad; verdad.
- **C. Nodos, relaciones y contexto**: todo es nodo y relación; el contexto.
- **D. Superficies y modelos**: las fuentes entran como árbol; el modelo.
- **E. Identidad, direcciones y anclas**.
- **F. Detectar cambios**.
- **G. Integridad: no perder ni corromper**.
- **H. Transparencia: nada se oculta**.
- **I. Reglas**.
- **J. Declarar en vez de programar**.
- **K. Frontera: sldb, plugins y consumidores**.
- **L. Una puerta y orden por anillos**.
- **M. Persistencia e historia**.
- **N. Automatización**.
- **O. kimun**.
- **Z. Reglas de trabajo**: no definen sldb, gobiernan cómo se construye. Van aparte porque no pasan la
  prueba 1 («si cambia, sldb deja de ser sldb»), pero las fuentes las repiten como principios.

---

## A. Qué es sldb

### A.1 Objeto y función

**A.1.1** sldb representa cualquier cosa con estructura derivable de forma determinista (documentos,
código, interfaces) como piezas direccionables, consultables y ancladas a su origen; Markdown es una
superficie, no el dominio, y sldb no es «un grafo de documentos Markdown».
- Fichas: C-001, C-002, P-001, P-002, P-003, P-004, J-072, K-007, K-037.
- Origen: contrato (identity.toml); JP textual en el rechazo de la definición vieja (J-072).
- Hoy: en parte. El código entra al store como documentos derivados, pero los nodos de significado
  y superficie solo se construyen desde Markdown (CAP-002, «Declarado y no encontrado» 2).

**A.1.2** La función de sldb es sensorizar: seguir partes de fuentes por hash y ancla para saber
cuándo cambian, no almacenar los documentos.
- Fichas: K-049, K-130, J-070, J-080, C-127, P-014, K-122, K-079 (el store guarda punteros, «para no convertirlo en un zapato chino»).
- Origen: JP textual (J-070, J-080); paráfrasis del dueño en kimun (K-049).
- Hoy: en parte. Los hashes detectan cambios (CAP-010, CAP-011), pero el store guarda shards con los
  valores de los campos.

**A.1.3** sldb ve, sintetiza y genera; no le exige nada a las fuentes: reconocer estructura no exige
someterlas a una plantilla previa.
- Fichas: K-119, K-008, K-123.
- Origen: JP textual (K-119, en kimun).
- Hoy: tiene que ser. Hoy un documento seguido necesita modelo y plantilla (ver D.2.1).

**A.1.4** El grafo es parte de sldb y no otro producto: texto y grafo son dos capas de un mismo
producto.
- Fichas: K-138, C-089, K-160.
- Origen: JP textual (K-138: «kgdb mas que congelado, está integrado en sldb»); contrato (ADR aceptado).
- Hoy: se cumple (`kgdb` se fusionó: C-213). Si el grafo es proyección o tiene dueño propio está en
  la contradicción 8.

### A.2 Lo que sldb no es

**A.2.1** sldb no es editor de Markdown, ni base de datos con exportación, ni generador de
documentación, ni base de datos de grafos.
- Fichas: P-009, C-096, C-029.
- Origen: contrato / documento sin autor.
- Hoy: se cumple.

---

## B. Fuentes y autoridad

### B.1 La realidad está afuera

**B.1.1** La realidad está en las fuentes (el código y los documentos de afuera), no en sldb; las
anclas existen para apuntar a la fuente.
- Fichas: K-130, K-139, K-147, C-078, P-021, A-027, P-020.
- Origen: JP textual (K-130: «la regla más importante de este repo»; K-139).
- Hoy: en parte. Ver la contradicción 6 (sldb «dueño del archivo»).

**B.1.2** Una fuente puede cambiar sin pasar por sldb y eso es normal: no hay una escritura
«a espaldas» que prohibir, solo cambios que detectar.
- Fichas: C-126, C-065, K-130.
- Origen: paráfrasis (anillos.md, JP 2026-11-26/27).
- Hoy: en parte. Se detecta por mtime y tamaño (C-065), pero los documentos viejos dicen que no se
  edita a mano (contradicción 6).

### B.2 Lo derivado no manda

**B.2.1** Lo reconstruible (índices, cachés, proyecciones, resultados de reglas) se puede borrar y
regenerar sin perder nada, y nunca tiene autoridad.
- Fichas: K-032, K-043, K-080, K-096, C-068, C-080, C-181, C-182, P-068.
- Origen: contrato (derived-store-boundary); paráfrasis del dueño en kimun (K-080).
- Hoy: se cumple (CAP-021).

**B.2.2** Entre una declaración y su índice manda la declaración: el store se reconstruye desde lo
declarado.
- Fichas: C-146, C-191, K-125.
- Origen: paráfrasis (núcleo 6.3 de kimun citado en la decisión del kernel).
- Hoy: se cumple (CAP-016).

**B.2.3** Canónico no es lo mismo que guardado: lo determinista no hay que guardarlo, hay que poder
verificarlo.
- Fichas: K-084, K-044.
- Origen: agente (equipo de kimun).
- Hoy: en parte.

**B.2.4** Las aristas estructurales (contención, composición) se derivan de la fuente al leer y no se
escriben: borrar una es cambiar la fuente.
- Fichas: C-150.
- Origen: agente (borrador de kimun elegido como núcleo de sldb, sin confirmar por JP).
- Hoy: se cumple (el índice de aristas se deriva de los documentos: CAP-038).

### B.3 Cada cosa conserva la autoridad de su origen

**B.3.1** Todo lo escrito dice quién lo escribió, con qué autoridad y por qué vía; el autor está en
el documento y no en el commit, y lo que no lleva firma vale lo mínimo.
- Fichas: C-171, C-172, C-173, C-175, C-178 (los hechos se producen igual y su juicio consulta la autoridad declarada), K-029, K-030.
- Origen: paráfrasis (decisiones del dueño del 2026-10-20 en provenance.md).
- Hoy: se cumple (CAP-032).

**B.3.2** Lo determinista es canónico, lo que sale de un motor es proyección y lo que afirma alguien
es una transacción con autor; la cadena de procedencia llega hasta la fuente.
- Fichas: K-044, K-083 (la autoridad se parte por clase: bytes, estructura, hechos), P-036.
- Origen: agente.
- Hoy: en parte.

### B.4 Verdad

**B.4.1** Registrar una afirmación (de una persona o de un modelo) no la establece: sldb juzga
consistencia entre hechos declarados, no es oráculo de verdad, y ningún motor decide verdad por
producir un resultado.
- Fichas: P-067, K-022, K-093, K-145.
- Origen: paráfrasis (D7 del dueño en P-067; kimun, «textual en espíritu»).
- Hoy: se cumple. Ver la contradicción 11 (autoridad del humano).

**B.4.2** Una huella prueba que algo no cambió; no prueba significado, ni equivalencia, ni que se
haya analizado la lógica.
- Fichas: K-016, K-060, K-103, P-089, A-013.
- Origen: paráfrasis (dueño en kimun, 2026-10-09 y 2026-11-14).
- Hoy: se cumple.

---

## C. Nodos, relaciones y contexto

### C.1 Todo es nodo y relación

**C.1.1** Las cosas significan por sus relaciones: lo importante no es el nodo, son sus relaciones.
- Fichas: K-003, K-118, K-054.
- Origen: JP textual (K-118).
- Hoy: en parte.

**C.1.2** El núcleo tiene solo nodos (de anclaje, de significado y de proyección) y relaciones
tipadas; las relaciones también son nodos.
- Fichas: C-135, J-048, K-002, K-116 (anclas a nodos estructurales y nodos puros con contenido), K-120.
- Origen: paráfrasis (decisión del kernel); JP textual en kimun (K-120).
- Hoy: tiene que ser.

**C.1.3** Un enlace del texto es una relación más y va al mismo índice que las demás.
- Fichas: C-136, J-048.
- Origen: paráfrasis.
- Hoy: tiene que ser. Los enlaces `[[…]]` viven aparte (CAP-009) y hay tres vocabularios de tipo de
  enlace (futuro.md).

**C.1.4** Las propiedades de un nodo también son relaciones (semánticas o estructurales); el hash y el
ancla a un blob de git son propiedades del nodo.
- Fichas: C-140, C-141, J-051.
- Origen: paráfrasis.
- Hoy: tiene que ser.

**C.1.5** A un nodo se le pueden meter cosas adentro, y esas cosas también pueden tener relaciones.
- Fichas: C-142, J-052, K-054, K-059.
- Origen: JP textual (J-052).
- Hoy: en parte (documento, sección y campo se anidan, pero un valor no es nodo: P-013).

**C.1.6** Una arista puede terminar en cualquier dirección estructural (una sección, un valor), no solo
en un documento.
- Fichas: C-122, J-015, P-027.
- Origen: paráfrasis (D5, confirmada por JP en J-014).
- Hoy: tiene que ser.

**C.1.7** Las propiedades de una relación (transitiva, acíclica, su cardinalidad) no son universales: las
fija su tipo dentro de su contexto.
- Fichas: K-067.
- Origen: paráfrasis (kimun P3, atribuido al dueño sin cita literal).
- Hoy: en parte (los tipos de relación declaran cardinalidad y si admiten ciclos: CAP-039, CAP-040).

### C.2 Contexto

**C.2.1** No hay nombres universales: todo nombre vale dentro de un contexto, y en sldb el primer
contexto es el store (un nombre simple resuelve en el store local).
- Fichas: K-004, K-066, K-127, C-069, C-121.
- Origen: paráfrasis (kimun lo llama «el principio 1 de todo» del dueño, sin cita textual).
- Hoy: en parte. Ver la contradicción 14 (modelos por nombre o por store).

**C.2.2** Cruzar de un contexto a otro (subir un nombre, declarar equivalencias o padres semánticos) es
curaduría explícita guardada como relación, nunca coincidencia de cadenas.
- Fichas: K-005, K-013, K-014 (el signo no es el símbolo; igualar cadenas no identifica), K-015, K-066, K-106, K-107, C-151.
- Origen: paráfrasis (dueño en kimun, 2026-10-09).
- Hoy: se cumple (CAP-046), con dos comandos que lo hacen distinto (capacidades, «Duplicados» 1).

**C.2.3** Lo mismo en dos fuentes son dos cosas; relacionarlas es explícito.
- Fichas: K-006, K-107, K-110.
- Origen: agente (concilio de kimun y fuente externa Matrix).
- Hoy: se cumple para documentos. Ver la contradicción 18.

---

## D. Superficies y modelos

### D.1 Las fuentes entran como árbol

**D.1.1** Toda fuente entra como árbol, nunca cruda; Markdown y código siguen el mismo camino y el
núcleo no los distingue.
- Fichas: C-002, C-140, P-004, K-007, K-063, K-070 (indexación estructural con tree-sitter), K-135, K-142, A-031 (sin estructura la composición es concatenación de cadenas).
- Origen: contrato (identity.toml); paráfrasis (C-140); JP en kimun (K-135).
- Hoy: en parte. El núcleo de árbol e IR solo lo usa Markdown; el código entra como hechos planos
  («Declarado y no encontrado» 1 y 2).

**D.1.2** sldb puede escribir código, no solo Markdown: es el caso fácil de lo que ya hace.
- Fichas: J-066, P-072.
- Origen: JP textual.
- Hoy: tiene que ser. No hay ruta de código a fuente («Declarado y no encontrado» 3).

**D.1.3** No todo se sigue: indexar es elegir qué parte de la estructura importa, y lo que no se elige
queda en el archivo sin ser error.
- Fichas: J-070, K-027, K-045, K-074, K-087, K-089, K-091, K-128, C-127, C-149.
- Origen: JP textual (J-070); paráfrasis del dueño en kimun (K-087, K-091).
- Hoy: en parte. Los modelos eligen campos, pero una sección no declarada hoy es error
  (contradicción 4).

**D.1.4** Escribir sobre la superficie no pierde lo que el autor escribió: el valor de un campo vuelve
byte a byte y los rangos de edición son exactos.
- Fichas: A-025, C-113, C-196, P-029.
- Origen: contrato (ADR de surface) y átomo.
- Hoy: se cumple para Markdown (CAP-003, CAP-005). Que la ida y vuelta completa sea obligación
  está en disputa (contradicción 2).

**D.1.5** Significado y forma de una fuente son representaciones separadas y ancladas; sin esa
separación sldb sería un conversor de formato.
- Fichas: C-027, C-028, P-011, P-055, K-039.
- Origen: contrato (layers.toml).
- Hoy: en parte (solo Markdown, sin test directo: CAP-002).

### D.2 El modelo

**D.2.1** Un documento no necesita modelo para existir; trabajar con fuentes como árbol no depende del
modelo, y validar contra él es un paso aparte.
- Fichas: C-125, P-072.
- Origen: paráfrasis (JP 2026-11-26 y 27).
- Hoy: tiene que ser. En disputa con «todo documento es instancia de una clase» (contradicción 3).

**D.2.2** El modelo es consecuencia y no base: una familia de nodos con propiedades estructurales
comunes se declara como árbol tipado.
- Fichas: C-137, J-048, J-051, K-024, K-073, K-155 (los modelos son elementos del árbol que se definen y proyectan para auditarse).
- Origen: paráfrasis (decisión del kernel); kimun P10.
- Hoy: tiene que ser. Los contratos de hoy dicen lo contrario (contradicción 3).

**D.2.3** Los objetos y estructuras de sldb no desaparecen: se absorben, y cada uno dice cómo se
expresa en nodos, contenido y relaciones.
- Fichas: C-143, J-052.
- Origen: JP textual.
- Hoy: tiene que ser.

**D.2.4** Una clase cambiada es otra clase: un documento se lee bajo el contrato con que se escribió, y
un cambio de contrato se informa como tal, no como documento dañado.
- Fichas: K-026, K-086, C-067.
- Origen: paráfrasis (kimun §18); contrato (README).
- Hoy: en parte (`contract_mutation` existe: C-067).

**D.2.5** Un modelo se define una vez, en el store que lo posee; los demás lo heredan y cada store
funciona solo aunque el dueño falte.
- Fichas: C-069, C-121, C-202, P-027.
- Origen: paráfrasis (C-121, confirmado por JP el 2026-11-26).
- Hoy: en parte (la herencia existe, CAP-018; la calificación por store no). Contradicción 14.

**D.2.6** Una clase es un criterio para indexar (por formato, función o contenido), y un nodo puede
llevar varias clases a la vez, una por eje.
- Fichas: K-115.
- Origen: JP textual (kimun, 2026-11-15).
- Hoy: en parte (un documento tiene un solo modelo; las etiquetas semánticas sí son varias: CAP-046).

---

## E. Identidad, direcciones y anclas

### E.1 Identidad

**E.1.1** La identidad de algo no es su hash ni su lugar: el hash verifica y la ruta ubica.
- Fichas: K-016, K-036, K-050, K-100, K-103, K-112, C-120, C-145, C-147.
- Origen: paráfrasis (correcciones del dueño en kimun, 2026-11-14; decisión del kernel).
- Hoy: tiene que ser. Qué es la identidad en positivo sigue abierto (contradicción 1).

**E.1.2** Identificador, contenido, hash y embedding son cuatro funciones separadas.
- Fichas: K-099.
- Origen: paráfrasis (dueño en kimun, «confirmada»).
- Hoy: en parte.

### E.2 Direcciones

**E.2.1** Una cosa se nombra por direcciones bajo el espacio del store, independientes de dónde vive en
disco: mover un archivo no cambia lo que es.
- Fichas: J-005, C-118, C-120, C-192, P-026, A-028.
- Origen: paráfrasis (idea aprobada por JP; la gramática es borrador: J-004, C-117).
- Hoy: en parte. Las referencias por ruta a través de un store enlazado fallan (J-028).

**E.2.2** Hay dos espacios de direcciones, estructural y semántico, con una sola gramática.
- Fichas: J-004, J-005, P-026, C-118, A-029.
- Origen: paráfrasis (JP aprobó la idea, no la ejecución).
- Hoy: tiene que ser. La misma dirección se escribe de cuatro formas (X-07, prop. 12).

**E.2.3** Todo lo que un consumidor necesita se alcanza por dirección, sin volver a leer el archivo a
mano.
- Fichas: A-033, P-022, C-062.
- Origen: documento / átomo.
- Hoy: en parte (CAP-034, CAP-071).

**E.2.4** Una dirección no depende de la posición: nombrar un ítem de lista por su posición está mal.
- Fichas: J-057, P-023.
- Origen: JP textual.
- Hoy: tiene que ser.

### E.3 Anclas

**E.3.1** Anclar es fundamentar: un ancla une lo afirmado con el lugar exacto que lo respalda y guarda
lo que vio; un ancla que solo resuelve no verifica nada.
- Fichas: C-154, C-155, C-147, C-161, C-170 (el alias de pron resuelve; verificar remite al ancla de sldb), K-010, K-069, K-105.
- Origen: contrato (anchoring.md, documento de autoridad); paráfrasis (kimun P5).
- Hoy: se cumple para código y documentos (CAP-057, CAP-058, CAP-059).

**E.3.2** Un valor hasheado puede venir de ejecutar algo y anclar su resultado.
- Fichas: J-067, J-077, K-052, K-072, C-131.
- Origen: JP textual («pedido antes y nunca cumplido»).
- Hoy: tiene que ser («Declarado y no encontrado» 4).

**E.3.3** Una referencia se resuelve por nombre y nunca por línea.
- Fichas: C-156, C-167.
- Origen: paráfrasis (dueño, 2026-10-19); contrato.
- Hoy: se cumple para código.

**E.3.4** El estado de un ancla se calcula al leer y nunca se escribe.
- Fichas: C-165, C-166, C-207.
- Origen: contrato.
- Hoy: se cumple.

---

## F. Detectar cambios

**F.1** Los hashes existen para detectar mutaciones sin guardar ni comparar el contenido entero.
- Fichas: J-070, K-031, K-081, C-029, C-127, P-014.
- Origen: JP textual (J-070).
- Hoy: se cumple.

**F.2** El árbol de Merkle de los hashes es la forma barata de saber qué cambió: se baja solo donde un
hash se movió y no se recalcula lo independiente.
- Fichas: J-080, C-064, C-130, A-034, K-012, K-076, K-091, K-092.
- Origen: JP textual (J-080).
- Hoy: se cumple (CAP-011). Cuántos niveles tiene el árbol lo dicen distinto los documentos (X-19).

**F.3** Hay una sola lógica de cambio: se ve una diferencia y se revisa, venga de sldb o de afuera.
- Fichas: C-126, K-011, K-047.
- Origen: paráfrasis.
- Hoy: en parte. `docs update` no corre reglas (futuro.md).

**F.4** Un cambio se clasifica por lo que cambió: el texto, los datos, el contrato o el parser.
- Fichas: C-066, C-067, K-081.
- Origen: contrato (README); paráfrasis (kimun §19).
- Hoy: se cumple para texto, datos y contrato. El contrato de parse no se registra.

**F.5** Que la fuente se haya movido respecto de lo registrado es una alerta, no un error; error es
solo lo roto o lo que viola un contrato.
- Fichas: C-157, C-159, C-179.
- Origen: paráfrasis (decisión del dueño, 2026-10-19).
- Hoy: se cumple (CAP-014).

**F.6** La huella se calcula sobre la forma canónica y no sobre cómo se guarda o se escribe: cambiar el
formato o comprimir no es cambiar el contenido.
- Fichas: C-168, K-077.
- Origen: contrato (code-anchoring.md); paráfrasis (kimun P14, atribuido al dueño).
- Hoy: se cumple para código (huellas normalizadas: CAP-057) y en `content_hash` frente a `source_hash`.

---

## G. Integridad: no perder ni corromper

**G.1** Nunca se pierden datos salvo pedido explícito, y todo queda explícito.
- Fichas: J-055, P-061, K-011.
- Origen: JP textual.
- Hoy: tiene que ser. Falta revisar cada operación contra la regla (futuro.md); al borrar el journal
  ya se perdió el `--reason` (K-164).

**G.2** Borrar algo con dependientes no borra en cascada ni se rechaza: se borra y los dependientes
quedan marcados sin soporte; lo que nada referencia se marca y se limpia según una política.
- Fichas: J-055, P-061, K-101, K-124, J-045.
- Origen: JP textual.
- Hoy: tiene que ser.

**G.3** Escribir varias cosas es todo o nada; si deshacer falla, se dice qué quedó sin restaurar.
- Fichas: A-021, A-022, C-187, C-188.
- Origen: átomo / contrato.
- Hoy: se cumple (CAP-029).

**G.4** Toda escritura pasa por la operación completa: un editor o una cara propone, sldb valida antes
de escribir y acepta o rechaza con una razón; nadie llama a la escritura pelada.
- Fichas: C-124, C-112, C-101, C-074, P-029, A-006.
- Origen: paráfrasis (decidido con JP, futuro.md); contrato (ADR de surface).
- Hoy: en parte. `docs update` no corre reglas, y una relación se detecta después de escrita (C-101).

**G.5** Un conflicto no pisa: se muestra y nadie lo mezcla solo.
- Fichas: P-030, C-088, C-048.
- Origen: documento / contrato.
- Hoy: se cumple (`ConflictError`).

**G.6** Leer nunca escribe ni reconcilia; reconciliar es explícito.
- Fichas: C-081, C-163, P-090, A-024.
- Origen: contrato.
- Hoy: se cumple según los contratos (no verificado en esta pasada).

---

## H. Transparencia: nada se oculta

**H.1** Ninguna pérdida de soporte se oculta: un ancla rota se declara, el sensor propone la
reconexión y la continuidad la declara alguien.
- Fichas: K-011, K-092, K-101, K-105, K-109 (la ausencia no termina una unidad; cerrar o re-anclar se declara), K-111, C-148, C-158.
- Origen: paráfrasis (dueño en kimun: «lo importante es la transparencia»).
- Hoy: en parte. Se avisa (`lost`, `reconnected`), pero la reconexión es automática
  (contradicción 5).

**H.2** Una alerta nunca es silenciosa, y un fallo siempre se reporta como fallo.
- Fichas: C-160, P-087.
- Origen: paráfrasis (dueño, 2026-10-19).
- Hoy: se cumple (CAP-014).

**H.3** La falta de dato no es dato: lo que no se pudo calcular es desconocido, nunca vacío, y un
predicado que nadie entiende es error y no un resultado vacío.
- Fichas: A-001, C-039, P-024.
- Origen: átomo / documento.
- Hoy: se cumple (CAP-012), pero la regla vive en comentarios de código (C-039).

**H.4** La ambigüedad es un error, nunca una elección silenciosa.
- Fichas: A-018, A-012, K-095.
- Origen: átomo.
- Hoy: se cumple en selectores y mapeo de campos.

**H.5** Una contradicción dentro de un contexto se marca y pide desambiguación; no se resuelve en
silencio ni bloquea lo demás.
- Fichas: K-023, K-068, K-095.
- Origen: paráfrasis (kimun P4, atribuido al dueño).
- Hoy: tiene que ser (no hay capacidad general; las reglas detectan casos sueltos).

**H.6** Lo que falta se informa y no se simula: lo no disponible se registra como no resuelto, con su
causa, y lo demás sigue.
- Fichas: A-006, A-007, A-023, C-009, P-049.
- Origen: átomo / contrato.
- Hoy: se cumple.

---

## I. Reglas

**I.1** Las invariantes de un documento son del modelo; las que relacionan varios documentos son
reglas declaradas.
- Fichas: C-026, C-166, C-206.
- Origen: paráfrasis (principio del dueño, 2026-11-05).
- Hoy: se cumple.

**I.2** sldb evalúa reglas; qué reglas existen lo escriben los consumidores como documentos.
- Fichas: C-180, A-016.
- Origen: contrato / átomo.
- Hoy: se cumple (CAP-048).

**I.3** Dentro de un store se razona en mundo cerrado: lo que no está no existe, y el evaluador no
inventa hechos ni guarda resultados.
- Fichas: C-181, C-184, P-070.
- Origen: paráfrasis (P-070, respuesta del dueño); contrato.
- Hoy: se cumple.

---

## J. Declarar en vez de programar

**J.1** Todo lo modelado es dato en un store, revisado por reglas; no una tabla Markdown ni un YAML
privado de un paquete.
- Fichas: C-049, A-019, A-020, C-190, K-035, K-131.
- Origen: contrato (AGENTS del workspace).
- Hoy: en parte.

**J.2** Una vista es un documento que declara qué leer y sldb la ejecuta; un hecho que sldb no calcula
entra como documento que alguien escribe, nunca como código Python que lo provee.
- Fichas: A-017, C-189.
- Origen: átomo; decisión DA1.
- Hoy: se cumple (CAP-049).

**J.3** Un estándar es una notación y no código: no hay una rama por notación; sldb tiene el mecanismo
y el contenido es de specIR.
- Fichas: C-050, C-103, C-104, C-105.
- Origen: contrato (ADR aceptado y AGENTS).
- Hoy: en parte (el mecanismo está; las notaciones siguen en sldb: X-05).

**J.4** Lo que vive suelto fuera de un mecanismo declarado de sldb entra a ese mecanismo; toda
transición pertenece a una máquina de estados, que es un tipo de documento más.
- Fichas: J-054, J-035, J-078, P-062.
- Origen: JP textual.
- Hoy: tiene que ser.

**J.5** Lo generado es materialización desde modelos y se puede regenerar; escribir a mano lo que se
puede derivar es duplicar la fuente.
- Fichas: K-123, K-117, C-011, P-040, P-088.
- Origen: JP textual (K-123); contrato (C-011).
- Hoy: en parte (C-011 no está mecanizado). Ver la contradicción 16.

---

## K. Frontera: sldb, plugins y consumidores

**K.1** Lo genérico de una base de datos va en sldb; deskops, specIR y los demás son plugins que
declaran su contenido encima.
- Fichas: J-036, J-037, J-065, J-006, J-079, P-012, P-015, P-016, P-017, C-072, C-210, A-016.
- Origen: JP textual (J-036).
- Hoy: en parte (los plugins todavía no lo son del todo).

**K.2** Si a sldb le falta algo genérico se agrega en sldb y no se reimplementa en el consumidor; lo
que nace en un plugin tiene que poder incorporarse hacia adentro.
- Fichas: C-053, P-031, J-054, J-062.
- Origen: JP textual (J-054, J-062); contrato (C-053).
- Hoy: tiene que ser (falta la definición de plugin).

**K.3** El producto no nombra nada de su propio repositorio: lo específico es el contenido del store,
no los modelos.
- Fichas: C-006, C-007, C-008, P-005 (selfdoc es producto: sus modelos no nombran el repo), P-084.
- Origen: contrato (identity.toml).
- Hoy: en parte (dos cruces de frontera: C-016).

**K.4** Las interfaces son editores bajo un solo contrato; los demás proyectos declaran y no dibujan,
y graph_ui no edita documentos.
- Fichas: C-052, C-055, C-111, J-064, P-077.
- Origen: contrato; paráfrasis (J-064).
- Hoy: tiene que ser.

---

## L. Una puerta y orden por anillos

**L.1** El store tiene una sola puerta, la API de sldb; nadie lee sus archivos internos.
- Fichas: C-024, C-051, C-100, C-114, C-197, A-008, P-079.
- Origen: contrato (AGENTS, ADR pron-is-archived).
- Hoy: en parte (deskops baja a `store/io`: C-041; seis funciones de `cli/` usadas desde afuera:
  C-017).

**L.2** Las caras (CLI, MCP, HTTP) no agregan operaciones ni lógica: toda cara tiene su operación,
declarada una vez.
- Fichas: J-016, P-059, P-065, C-032, C-108, C-110.
- Origen: JP textual (J-016).
- Hoy: tiene que ser (cuatro caras con nombres y subconjuntos distintos: C-107).

**L.3** Las operaciones son ortogonales: crear, leer, cambiar y borrar valen para todo tipo de nodo y de
arista, hay operaciones sobre el store entero y hay una sola lógica de navegación.
- Fichas: J-003, J-010, P-063.
- Origen: paráfrasis.
- Hoy: tiene que ser.

**L.4** El sistema se ordena en anillos concéntricos y cada uno usa solo los de adentro.
- Fichas: J-011, J-059, J-074, P-064, C-019, C-025 (el núcleo no consulta estado global), C-124, J-058.
- Origen: JP textual («demosle», J-074; la hipótesis de J-058); el reparto concreto es del agente.
- Hoy: tiene que ser (el mapa de ejes no es DAG; nudo de 23 ejes).

---

## M. Persistencia e historia

**M.1** Hay una sola puerta de persistencia y una de grafo, y el backend queda abierto (archivos,
Postgres, más adelante kimun).
- Fichas: C-128, C-129, C-203 (borrador: un store genérico que no sabe qué es un documento), J-068, J-075, K-098 (un motor es cualquier proceso que cumpla el contrato).
- Origen: paráfrasis; JP textual (J-068, Postgres a corto plazo).
- Hoy: tiene que ser (unas 90 piezas leen y escriben archivos directo).

**M.2** La persistencia guarda primero lo propio de sldb (lo seguido, hashes, anclas, relaciones) y,
como función segunda, puede guardar documentos enteros por nodos.
- Fichas: J-071, C-129.
- Origen: JP textual.
- Hoy: en parte. Ver la contradicción 9.

**M.3** El motor es dueño de todo el grafo, y el grafo se apoya en un motor que ya existe en vez de
inventar el recorrido.
- Fichas: J-022, J-068, P-071, C-212 (un adaptador emite hechos de relación sin volverse un segundo almacén de grafo).
- Origen: JP textual.
- Hoy: tiene que ser. Ver las contradicciones 8 y 13.

**M.4** El pasado se le pregunta a git: sldb no lleva un registro paralelo de su historia.
- Fichas: C-077, C-079 (el índice se versiona porque su historia es la del árbol), C-085, C-174, A-015, P-019, K-129, K-133, K-134.
- Origen: paráfrasis (decisión del dueño, 2026-10-29); JP textual en kimun (K-133).
- Hoy: se cumple (CAP-031). Queda el registro de lotes para deshacer (C-087, CAP-030). Ver la
  contradicción 10.

---

## N. Automatización

**N.1** La automatización va por etapas (hooks y árbol de hashes, alertas, daemon, intermedios, agente)
y cada etapa funciona sin las siguientes: el daemon acelera, nunca es requisito, y su aviso tiene que
poder activar a un agente.
- Fichas: J-038, J-039, P-073, P-074, K-057.
- Origen: paráfrasis (orden fijado por JP el 2026-11-26).
- Hoy: en parte (hooks y alertas existen a pedido; no corren solos).

---

## O. kimun

**O.1** La lógica del núcleo de sldb es la de kimun, porque todo lo que viene después va a envolverlo;
el spec describe esa lógica, no el código de kimun.
- Fichas: J-047, J-021, J-053, C-133, C-134, C-144, P-070.
- Origen: JP textual (J-047).
- Hoy: tiene que ser (J-053: no se migra en este refactor).

---

## Z. Reglas de trabajo

No definen qué es sldb: si cambian, sldb sigue siendo sldb. Las dejo juntas porque las fuentes las
presentan como principios y deciden casos reales del repo.

**Z.1** Una identidad que no rechaza nada no es identidad; la regla que decide qué pertenece vale más
que el inventario de lo que sobra.
- Fichas: C-010, C-014, P-038, P-041.
- Origen: contrato (identity.toml); agente.

**Z.2** Una afirmación que se puede verificar necesita un chequeo que falle; una puerta vacía o en rojo
permanente no sirve, y la puerta va antes que la reparación.
- Fichas: A-002, P-043, P-044, P-045, P-046, P-047, P-048, P-049.
- Origen: agente / átomo.

**Z.3** Una capacidad sin segundo caso es una hipótesis, no una propiedad.
- Fichas: P-050, C-004.
- Origen: agente; contrato.

**Z.4** Las fronteras las traza el código limpio: un grafo difícil de leer tiene las fronteras mal
puestas, y una unidad es lo que se puede quitar sin que el resto se caiga.
- Fichas: K-121, J-058, J-069, C-037, C-060, P-052, P-056.
- Origen: JP textual (K-121).

**Z.5** El código sin uso se borra porque git lo conserva; paridad con algo retirado son las mismas
capacidades con un test cada una, nunca el mismo código.
- Fichas: C-054, C-056, K-134, P-039.
- Origen: JP textual (K-134); contrato.

**Z.6** Un ADR no lleva cosas sin probar, y una idea que gustó no es una decisión.
- Fichas: J-020, J-013.
- Origen: JP textual.

**Z.7** Primero tierra firme: la base funcionando antes que lo que viene después, sin mezclar el núcleo
con lo posterior.
- Fichas: K-075, J-029, J-053.
- Origen: JP textual (J-029, J-053); paráfrasis (K-075).

**Z.8** Quien conoce la conclusión esperada la confirma: un diagnóstico o una crítica la hace alguien
que no la recibe.
- Fichas: P-051.
- Origen: agente (lo recoge también la metodología: «ningún subagente recibe mis conclusiones»).

---

## Lo que dejé fuera y por qué

**Mecanismos** (no pasan la prueba 2: dependen de la implementación). Algunos aparecen arriba como
apoyo de un principio, nunca como principio propio: C-012, C-013, C-019, C-023, C-046, C-048, C-057,
C-058, C-063 a C-071, C-073, C-083, C-164, C-169, C-176, C-177, C-183, C-186, C-190 a C-192, C-196 a
C-198; A-004, A-009, A-010, A-011, A-020, A-024, A-026, A-029, A-034; P-054, P-057, P-058, P-060,
P-075; K-113, K-114, K-154. Ejemplos: el límite de líneas por archivo, `model_hash = sha256(...)`, los
niveles de permiso del MCP, el ancla `doc:Model:name@sha256`.

**Hechos de implementación** (dicen cómo es, no cómo tiene que ser): C-003, C-004, C-015 a C-017, C-020
a C-022, C-031 a C-036, C-038, C-040 a C-045, C-059, C-061, C-076, C-084, C-087, C-098, C-107, C-116,
C-185, C-199 a C-201, C-211, C-213, C-021; P-013, P-053, P-078, P-080, P-081, P-034; K-148, K-153,
K-159. Sirvieron para marcar «Hoy». P-025 también: el propio documento dice que es una limitación del
motor y no parte del contrato.

**Decisiones de proceso, orden y calendario** (cuándo y en qué orden, no qué es sldb): J-001, J-002,
J-009, J-017, J-019, J-025 a J-027, J-029 a J-034, J-041 a J-044, J-046, J-060, J-061, J-063, J-069,
J-073, J-081 a J-084; C-018, C-109; K-017 (estado de D0 en kimun), K-061, K-062, K-149, K-150; P-042
(declarar el repo activo: resolvió una contradicción de estado, no dice qué es sldb).

**Capa G de kimun y la verdad formal** (sentido contra verdad, evaluación por matrices, embeddings).
JP fijó que G va después (K-053) y no es parte de sldb hoy: K-018 a K-021, K-055, K-056, K-058, K-065,
K-071, K-074 (salvo lo usado en D.1.3), K-078, K-094, K-102, K-144, K-146, K-162.

**Lenguaje y forma de kimun** (Clojure, homoiconicidad, sci, kimun como producto). J-053 dice que no
es trabajo de este refactor; la parte lógica ya está en O.1: K-034, K-125, K-136, K-137, K-140, K-141,
K-151, J-049, J-050, C-138.

**Superado o reemplazado por una fuente más reciente o de más autoridad**: P-006, A-030, K-040, K-042,
K-104, K-152, K-153, C-093 (journal), C-098, C-205, J-007, J-008, J-012, J-023.

**Del ecosistema y no de sldb, o demasiado de un caso**: A-003 (cómo leer el desk), A-005, A-014, A-032
(diagramas), P-018, P-033 (congelar una composición por consulta), P-037, P-069 (gates de tareas,
de deskops), P-085, P-091, C-047, C-075, C-082, C-086, C-091, C-094, C-123 (los ids actuales no limitan
el diseño: es libertad de diseño, no principio; P-028 dice lo mismo como propuesta sin cerrar), C-193, C-194, K-001 (ya está en la metodología).

**Revisadas una por una en la segunda pasada** (cada una con su razón):

- **K-009** (el conocimiento se forma desde fuentes estructuradas y principios recibidos por instrucción).
  Es la definición de conocimiento de kimun (P1, capa G). En sldb no decide ningún caso: lo que sí
  aplica ya está en B.1.1 (las fuentes) e I.2 (reglas declaradas). No pasa la prueba 3.
- **K-028** (el modelo de generación admite muchas expresiones, sin recuperar una única). Es uno de los
  dos lados de la contradicción 2 (reversibilidad). Ponerlo en el cuerpo resolvería el conflicto.
- **K-064** (P1 a P15 «son del dueño»). No afirma nada sobre sldb: atribuye autoría. La usé para fijar el
  origen de K-065 a K-078 como «paráfrasis», no «JP textual», porque ningún P tiene cita literal.
- **K-156** (lectura del coordinador: el núcleo son modelos y grafo; cinco conceptos sobreviven). Es
  inferencia de un agente del 2026-11-17, anterior a la decisión de JP del 2026-11-26 que pone el
  modelo como consecuencia (C-137). Choca con D.2.2: va a la contradicción 3.
- **C-099** (la fuente de verdad sigue siendo un documento legible y no un registro de grafo). Sale de un
  ADR reemplazado («no es autoridad vigente»). Lo que dice ya lo sostiene B.1.1 con fuentes de más
  autoridad, y su lado «documento contra grafo» es parte de la contradicción 7.
- **C-092** (el índice de aristas se reconstruye en la misma escritura que cambia el documento). Es la
  forma en que hoy se cumple B.2.1 sobre archivos; con el motor externo de M.3 puede ser otra. No pasa
  la prueba 2.
- **C-095** (los análisis de grafo excluyen por defecto las relaciones derivadas). Es un valor por
  defecto de una consulta, no algo que haga a sldb ser sldb.
- **C-097** (networkx como dependencia dura). Elección de biblioteca: no pasa la prueba 2, y M.3 la
  reemplaza por un motor externo.
- **C-102** (pasan a sldb un registro persistente de movimientos y el deshacer entre sesiones). Es uno
  de los lados de la contradicción 10 (un registro propio frente a git).
- **C-132** (qué va en los anillos 0b y 1). El reparto concreto es del agente y depende del código de
  hoy; JP confirmó el reparto, no cada casilla. El principio está en L.4.
- **C-204** (se cancela el retiro de `runtime/edges/`). Decisión sobre una capa del código de hoy.
- **K-132** (dos tipos de caché: código comprimido y código explícito). Mecanismo de kimun para indexar
  una base de código entera; no pasa la prueba 2.
- **K-126** (JP rechazó un diseño de un agente porque «no entiende … la filosofía del proyecto»). Es un
  hecho de proceso: no dice qué es sldb.
- **J-024** (JP rechaza la pregunta P4 sobre la invalidación del índice). Rechaza el corte de una
  pregunta, pero las fichas no registran qué corte proponía; sin eso no decide ningún caso.
- **J-040** (hace falta un plugin de compilación de contexto, estado y «harness»). Es una decisión
  sobre un plugin futuro y sin especificar; por K.1 su contenido no es de sldb.
- **P-076** (resumen de cuatro ADR del 2026-11-25). Cada parte ya está ubicada con su fuente propia:
  J.3, L.1, L.2 y K.4.

**Preguntas abiertas** (no afirman nada todavía): C-005, C-042, C-106, C-115, C-117, C-139, C-153,
C-208, C-209, J-018, J-085, K-157, K-158, K-161, K-163, K-164, P-066, P-082, P-083.

**Capacidades sin principio que las justifique** (de `fichas/capacidades.md`; ninguna clase de arriba
las pide): CAP-019 y CAP-024 (driver de merge y política de gitignore: sirven al mecanismo de archivos
en git), CAP-013 (lectura guardada: seguridad, no principio de sldb), CAP-020 (migrar versiones),
CAP-027 (reemplazar texto en un archivo plano), CAP-036 (explore), CAP-043 (centralidad y similitud
estructural del grafo), CAP-053 (compilar un spec de componentes), CAP-054 y CAP-055 (similitud y
emparejamiento con diagramas), CAP-063 (click, sin uso), CAP-071 (superficie `legacy`, contra Z.5),
CAP-073 (inbox del desk), CAP-074 (bench), CAP-075.

**Principios sin capacidad**: son los marcados «tiene que ser»: A.1.3, C.1.2 a C.1.4, C.1.6, D.1.2,
D.2.1 a D.2.3, E.1.1, E.2.2, E.2.4, E.3.2, G.1, G.2, H.5, J.4, K.2, K.4, L.2 a L.4, M.1, M.3, O.1.

---

## Contradicciones que no pude ubicar

No las resuelvo. Cada una dice qué fichas chocan; donde las fichas de extracción ya la habían visto, lo
indico.

1. **Qué identifica a un documento.** Un id propio que nace al marcarlo (C-145, J-056, K-112) contra
   la dirección estructural como identidad (C-119) contra `Model:name` en reglas y aristas (X-07)
   contra la posición en un DAG semántico (P-032) contra «dejemos de hablar de identidad porque
   confunde» (K-129). El contrato D0 del concilio fija un id acuñado al marcar (K-108), mientras que la
   corrección del dueño dice que la representación sigue por elaborar y no aprueba ninguna codificación
   (K-051). También J-005 (dos formas de nombrar) contra C-119 (una dirección nombra una
   cosa). Ya vistas: X-07, C-01, C-08, prop. 12.
2. **Reversibilidad.** Obligación de volver a la superficie (C-001, C-028, C-113, P-002) contra «la
   ida y vuelta idéntica deja de ser obligación» y modelos de lectura y de generación distintos (C-152,
   K-028, K-046, K-048, K-088). La propuesta del coordinador de kimun (K-157) vuelve a la plantilla única. Ya vistas:
   X-08, C-10.
3. **El modelo: base o consecuencia; documento con o sin clase.** El modelo pydantic como base (C-030,
   C-071, P-035) contra «el modelo es consecuencia» (C-137, J-048). La lectura del coordinador
   de kimun pone los modelos como una de las dos mitades del núcleo (K-156). Y «todo documento es instancia de
   una clase, no hay documentos sin clase» (K-025, K-085, K-143) contra «un documento no necesita
   modelo» (C-125, P-072). Ya vista en parte: X-09.
4. **Secciones que el modelo no declara.** Error en `lint` y `stores check` (C-162), y un `#` en medio
   de un campo es una declaración que falta (P-086), contra «no es error ni ruido: queda en el archivo»
   (C-149, K-089). Ya vista: X-10.
5. **Reconexión de anclas.** Automática con alerta cuando hay un único candidato (C-158) contra «no es
   automática: el sensor propone y la continuidad se declara» (C-148, K-111). Ya vista: X-11.
6. **Quién manda sobre el archivo.** El Markdown es canónico y el store no es fuente de verdad (P-020,
   P-021, A-027) contra «sldb es dueño del archivo; no se edita a mano» y ninguna superficie escribe
   Markdown directo (C-062, P-022, P-029) contra «una fuente puede cambiar sin pasar por sldb» (C-126,
   K-130). Ya vista en parte: prop. 11.
7. **Tres caras equivalentes o una fuente.** Documento, store y grafo como tres proyecciones de un
   contrato, «ninguna es la original» (P-007, P-008, P-010) contra «la realidad está en las fuentes» y
   «el grafo es proyección, no segunda fuente de verdad» (K-130, C-078, C-090).
8. **El grafo: derivado o con dueño propio.** S, M y G son derivados y no se guardan (C-195), el grafo
   es proyección (C-090) y paquete aparte (K-082), contra «el motor es dueño de todo el grafo» y una
   persistencia que guarda relaciones (J-022, C-129). Un pool contra tres capas: C-04.
9. **Guardar contenido.** No se guarda copia de las fuentes (K-031, K-081, C-127, P-014) contra «la
   persistencia tiene que poder guardar documentos enteros» (J-071, C-129) y contra el contenido
   `inline` opcional de kimun (C-12). JP dice que no es la primera función, pero no lo concilia con
   K-031. Además el store de hoy guarda shards con valores de campo.
10. **Historia propia o git.** Journal por store encadenado por hash en un ADR aceptado (C-093) y «nada
    existente se modifica: toda mutación produce una revisión nueva» (K-041, K-033) contra «el pasado se
    le pregunta a git» y el journal retirado (C-077, C-085); en medio, el registro de lotes vuelve
    (C-087) y el ADR de pron manda a sldb un registro persistente de movimientos (C-102). Ya vistas: X-01, C-05, prop. 8.
11. **Autoridad del humano.** «El humano tiene la autoridad máxima» (K-097) contra «lo que dice un
    humano puede estar mal» y «registrar no basta para establecer» (K-145, K-022). Ya vista: C-07.
12. **Quién tiene la verdad semántica.** sldb la posee para lo que sigue (C-193) contra «sldb no debe
    competir con `specyaml/`» (C-075). Ya vista: X-16.
13. **Cuánto grafo es de sldb.** sldb con capacidades mínimas y el razonamiento fuera (P-085), y «nada
    de esto lo vuelve una base de datos de grafos» (C-096), contra «el motor es dueño de todo el grafo»
    (J-022) y Datalog dentro de sldb (P-070). Ya vista: prop. 9.
14. **Modelos entre stores.** Un nodo por nombre de modelo, el mismo en todos los stores (C-070),
    contra modelos calificados por el store dueño (C-121, P-027). Ya vista: X-06.
15. **Persistencia: abierta o definida.** «Nos falta definir persistencia» (J-049, C-139) contra «eso
    ya está definido» (J-076), y anillos.md la lista como abierta.
16. **Lo generado.** «La verdad son los datos de la instancia más su modelo; el archivo es proyección»
    (K-090) contra «materializaciones desde modelos; las fuentes son las de cualquier otro proyecto»
    (K-123). Ya vista: C-03.
17. **El daemon.** Su única función es el latido para recalcular señales (K-057) contra un daemon que
    además puede activar un agente (J-038).
18. **Un símbolo o dos unidades.** Muchos signos, un solo símbolo y un solo nodo (K-038) contra «dos
    marcas son dos unidades aunque lo leído sea idéntico» (K-110, K-107). Ya vista: C-09.
19. **Qué aristas de código emite sldb.** No debe emitir aristas de dependencias de código como verdad
    semántica (P-037) contra 1.279 documentos derivados de `ast.parse` y el código como superficie del
    mismo núcleo (C-003, C-002). Ya vista: prop. 10.
20. **Qué es «superficie».** Tres superficies de un texto (superficie, significado, topología: P-011)
    contra dos superficies, autorada y derivada (C-002, P-004), contra el par MeaningNode y SurfaceNode
    (C-027). La palabra tiene al menos tres sentidos. Ya vista: prop. 16.
21. **El kernel de Clojure.** Archivado como «otra dirección de producto» (C-205) contra «todo lo que
    viene después va a envolver a kimun» (C-134, J-047). Ya vista: X-20.
22. **Sin legado.** «No se tolera código legado ni carpetas compat» (C-056) contra la superficie
    `legacy` documentada y el shim `kgdb` (X-15, CAP-071).
23. **El documento como raíz de autoridad.** kimun v2 retira «documento como raíz de autoridad» y pone
    el pool de nodos como fuente de verdad (K-048, K-040), contra JP: «en kimun también el documento es
    la fuente, ¿para qué crees que tenemos anchor?» (K-139) y «la realidad existe en el código de
    afuera» (K-130). K-040 ya está marcada como revisada, pero K-048 no.
