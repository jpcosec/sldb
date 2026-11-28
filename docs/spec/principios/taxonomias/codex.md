# Qué es sldb · taxonomía de sus principios

**sldb es un sistema para representar cualquier fuente cuya estructura se pueda derivar de manera determinista —un documento, código o una interfaz de programa— como un documento cuyas partes se pueden nombrar, consultar, relacionar y editar conservando el vínculo con su origen.** Esta es la identidad declarada del producto (contrato, C-001, C-002, C-027, C-028). La misma representación debe servir para leer la fuente y para expresar un cambio en ella. Hoy ese recorrido de ida y vuelta existe para Markdown. Del código, sldb ya extrae símbolos y relaciones y puede comprobar anclas, pero todavía no escribe el cambio de vuelta por el mismo camino (CAP-001, CAP-005, CAP-056, CAP-058, J-066).

Una función y el párrafo que la describe muestran para qué sirve esa representación. La función tiene una estructura en el código. El párrafo puede afirmar algo sobre ella. Un ancla registra qué parte de la función se observó al hacer esa afirmación. Si el cuerpo cambia, sldb puede señalar que cambió el soporte del párrafo, aunque sus palabras sigan intactas. Decidir si la afirmación aún vale requiere volver a mirar lo observado (C-154, C-155, K-060, CAP-057, CAP-058).

## Cómo se organiza esta definición

Las tres ramas de la taxonomía responden a preguntas distintas sobre ese mismo ejemplo.

- **La representación (§1–2)** explica cómo se pasa de la fuente a partes con nombre y de esas partes a un grafo en el que el párrafo puede referirse a la función.
- **El conocimiento que conserva el store (§3–4)** explica qué se sabe de esa relación, quién responde por ella y qué debe revisarse si cambia la función.
- **El producto que opera sobre esa representación (§5)** fija qué hace sldb por sí mismo y qué declara un proyecto para darle un uso concreto.

Borrador para JP, 27 de noviembre de 2026. Cada fila contiene una proposición. El número la vincula con su evidencia en el anexo. **Hoy** indica que la ficha de capacidad muestra el comportamiento en el alcance indicado. **Tiene que ser** señala que falta, aunque exista una parte. La norma procede de JP, kimun o los contratos, nunca del mero hecho de encontrar código. Las fechas corresponden a las palabras citadas, no a esta redacción. Los números § remiten al núcleo de kimun. La aprobación de esta lista sigue pendiente. [Método](../metodologia.md) · [Identidad](../../../../contracts/identity.toml) · [Futuro](../futuro.md)

## La representación

### 1. La fuente y sus partes

| Nº | Principio |
|---|---|
| 1.1 | El núcleo toma el árbol de una fuente y opera sobre sus partes del mismo modo cuando el árbol proviene de Markdown, de código o de una interfaz de programa. |
| 1.2 | Un modelo declara la estructura que comparte una familia de fuentes y se puede aplicar después de reconocer sus partes. |
| 1.3 | El grafo representa las partes como nodos que pueden contener otros nodos y expresa sus propiedades y enlaces como relaciones tipadas, tanto estructurales como semánticas. |
| 1.4 | La representación permite trabajar en ambos sentidos, desde la superficie hacia su significado y desde el cambio solicitado hacia una expresión en la superficie de origen. |

### 2. El grafo de partes y relaciones

| Nº | Principio |
|---|---|
| 2.1 | Una cosa se puede nombrar por su lugar en la estructura o por su significado dentro del espacio de nombres del store, aunque cambie su ubicación en disco. |
| 2.2 | Las partes se pueden consultar y tomar como destino de una relación con la precisión necesaria para distinguir un documento, una sección o un valor. |
| 2.3 | Un símbolo adquiere sentido por sus relaciones en el contexto de su fuente y extender ese sentido a otro contexto exige declarar la correspondencia. |
| 2.4 | Un ancla permite comprobar qué observación de una fuente sostiene una afirmación, tanto si se observó una parte de la fuente como si se evaluó algo sobre ella. |
| 2.5 | sldb permite preguntar tanto qué dice un documento como qué se desprende de sus relaciones con otros documentos del corpus. |
| 2.6 | Los nodos y las aristas admiten las mismas operaciones básicas de creación, lectura, cambio y borrado, y se recorren desde una dirección siguiendo relaciones y filtrando por predicados. |

## El conocimiento que conserva el store

### 3. Fuente, declaración y dato derivado

| Nº | Principio |
|---|---|
| 3.1 | La fuente responde por lo que contiene, quien declara una relación responde por ella y una expresión generada remite a los datos y al modelo que la produjeron. |
| 3.2 | Se puede descartar y reconstruir lo derivado conservando íntegros las declaraciones, su procedencia y los vínculos que permiten verificarlas. |
| 3.3 | El store conserva qué partes de las fuentes se eligió seguir, qué relaciones se registraron y qué evidencia permite volver a comprobarlas. |

### 4. Vigencia de lo registrado

| Nº | Principio |
|---|---|
| 4.1 | Una huella permite distinguir qué cambió en lo observado según el criterio que se usó para observarlo. |
| 4.2 | Un cambio en la fuente, incluso hecho por fuera de sldb, obliga a revisar lo que depende de la parte cambiada y permite dejar intacto lo independiente. |
| 4.3 | Solo se pierde lo que se pidió perder explícitamente, por lo que al borrar un soporte se conservan sus dependientes y se señala cuáles quedaron sin él. |
| 4.4 | Cuando se aplica un modelo, este responde por las invariantes del documento y las restricciones que involucran a varios documentos se declaran y comprueban entre ellos. |
| 4.5 | sldb comunica cuándo cambió la fuente que respaldaba una afirmación y distingue ese aviso de un error por rotura o incumplimiento de contrato. |

## El producto que opera sobre esa representación

### 5. Núcleo, operaciones y plugins

| Nº | Principio |
|---|---|
| 5.1 | sldb ofrece el mecanismo que cualquier proyecto puede usar y cada proyecto o plugin declara el contenido que le da un uso particular. |
| 5.2 | El núcleo opera sobre la estructura por sí solo y las operaciones que necesitan validar, coordinar o presentar un cambio dependen de las más internas. |
| 5.3 | Cada interfaz invoca la misma operación completa de sldb para un mismo cambio, con las verificaciones que le corresponden. |
| 5.4 | Un comportamiento que sldb reconoce se declara con su mecanismo común, de modo que se lo pueda consultar y verificar como a los demás datos. |
| 5.5 | El propio repositorio usa el producto bajo las mismas condiciones que otro proyecto y así pone a prueba lo que se ofrece como genérico. |

## Anexo · origen, cruce con kimun y prueba de cada proposición

«Paráfrasis» indica que la fuente resume a JP. «Contrato» conserva la autoridad del documento sin atribuirle una cita de JP. «Agente» identifica una inferencia que aún necesita confirmación. Una cita breve solo avala las palabras entre comillas. El cruce con kimun sigue la dirección textual de JP del 26-11-2026, «la logica de kernel que tengamos sea la misma logica de kimun» (J-047, C-134). J-053 y C-144 distinguen esa dirección de adoptar hoy la implementación de kimun. [Kimun](../fichas/kimun.md) · [Contratos y ADR](../fichas/contratos-y-adr.md) · [Palabras de JP y átomos](../fichas/palabras-de-jp-y-atomos.md) · [Propuestas](../fichas/propuestas-y-specs-viejos.md) · [Capacidades](../fichas/capacidades.md)

| Nº | Origen y fichas de apoyo | Cruce con kimun | Estado y caso que decide |
|---|---|---|---|
| 1.1 | Contrato C-001, C-002, C-027, P-001 a P-004. JP rechazó la definición por Markdown, «eso está pesimo» (27-11-2026, J-072). | Igual a §2, K-007, K-063. | **Tiene que ser.** CAP-001, CAP-002 y CAP-056 muestran dos caminos distintos. Markdown llega a nodos de superficie y significado, el lector de código entrega hechos planos. Convertir esos hechos en fichas Markdown no satisface el árbol común. |
| 1.2 | Paráfrasis J-048, J-051, C-125, C-137, C-140. | Igual a §2.1 y §5, K-008, K-024, K-073. Conflicto con §5.1 si se exige clase al recibir la fuente. | **Tiene que ser.** CAP-001 ya lee estructura sin plantilla, pero CAP-004 y CAP-006 pasan por el modelo para obtener documentos tipados. El spec debe poder describir una fuente todavía sin modelo. |
| 1.3 | JP textual, «a los nodos se le pueden meter cosas adentro. esas cosas pueden tener relaciones tambien» (26-11-2026, J-052). Paráfrasis para los tipos y las propiedades, J-048, J-051, C-135, C-136, C-142. | §1 y §1.1 para las relaciones, K-002, K-003. La inclusión del enlace de prosa es propia de sldb. | **Tiene que ser.** CAP-038 y CAP-040 reconocen relaciones tipadas, pero el enlace de prosa de CAP-009 aún tiene un camino separado del índice general. |
| 1.4 | Contrato C-001, C-021, C-028, P-002. Para escribir código, J-066 recoge el fragmento «es de hecho el caso facil de lo que ya estamos haciendo con markdown» (JP, 27-11-2026). | Propio de sldb al editar fuentes. §5.4 admite generar varias expresiones, K-028. El alcance de la reversibilidad está en conflicto. | **Tiene que ser.** CAP-003 a CAP-005 y CAP-026 permiten editar y volver a leer Markdown. CAP-056 y CAP-061 leen código o generan documentación, sin devolver un cambio al símbolo original. |
| 2.1 | Paráfrasis J-004, J-005, C-117, C-118, C-120, P-026, A-029. JP aprobó la idea de los dos espacios, no su gramática. | Coincide con la distinción estructural y semántica de K-104. El namespace del store es propio de sldb. | **Tiene que ser.** CAP-018, CAP-036 y CAP-071 permiten localizar y buscar, pero J-028 registra referencias entre stores que fallan al depender de la ruta. |
| 2.2 | Contrato C-001 y paráfrasis de la confirmación D5, J-014, J-015, C-122, P-027, A-033. | Propio de sldb en esta forma operativa, afín al ancla de §2.3. | **Tiene que ser.** CAP-034 y CAP-059 alcanzan partes del documento. J-057 rechaza que la posición actual baste para seguir el mismo ítem al reordenar la lista. Sigue abierta la representación de su identidad. |
| 2.3 | Paráfrasis de JP en kimun, K-004 a K-006, K-014, K-015, K-066, K-106. Aplicación a sldb, C-151. | Igual a §1.2–1.4 y §3.1–3.2. | **Hoy**, para etiquetas con equivalencia declarada entre stores, CAP-046. Dos etiquetas escritas igual no justifican por sí solas una equivalencia curada. La durabilidad de la declaración se evalúa en 3.2. |
| 2.4 | Contrato C-147, C-154, C-155. JP textual, «algunos valores hasheados pueden venir de ejecutar algo y anchorear su resultado» (27-11-2026, J-067, diferido en J-077). | Igual a §2.3, K-010, K-072. | **Tiene que ser.** CAP-042, CAP-058 y CAP-059 ya guardan evidencia de destinos, símbolos y documentos. Falta anclar el resultado ejecutado. Un alias que solo lleva a la fuente no permite comprobar qué se observó. |
| 2.5 | Contrato de arquitectura aceptado, C-091 y C-096. El ADR atribuye la decisión al dueño, sin atribuirle literalmente cada frase. | Propio de sldb, afín al núcleo de kimun §1 y §4. | **Hoy.** Se puede leer el campo que contiene una referencia (CAP-034) o preguntar qué documentos dependen de su destino recorriendo aristas (CAP-038, CAP-041, CAP-043). |
| 2.6 | Paráfrasis de JP del 25 y 26-11-2026, J-003, J-010 y P-063. | Propio de sldb en su forma operativa. | **Tiene que ser.** Hay operaciones sobre documentos y relaciones y un lenguaje de predicados (CAP-025, CAP-037, CAP-040). La navegación y la escritura todavía tienen rutas diferentes según el objeto. Para una arista derivada queda abierta la semántica del borrado. |
| 3.1 | JP textual sobre los documentos generados, «MATERIALIZACIONES DESDE MODELOS» (sesión del 15–16-11-2026, K-123). Paráfrasis K-029, K-030, K-083. Contrato C-078, C-171, C-175. | Igual a §6 y §6.1. | **Hoy**, en las fuentes autoradas y las proyecciones de código de CAP-032 y CAP-061 a CAP-063. Corregir la ficha generada a mano no corrige el símbolo del que se extrajo. El alcance de la autoridad semántica sigue en disputa. |
| 3.2 | Paráfrasis de kimun K-032, K-043 y contrato C-080, C-146, C-151, C-182, C-191. A-015 registra la decisión sobre el store y la caché. | Igual a §6.3. | **Tiene que ser.** CAP-016 y CAP-021 reconstruyen índices y cachés. Los padres y equivalencias de etiquetas declarados a mano viven solo en la caché de CAP-046 y se pierden al borrarla. Versionar un índice tampoco le da autoridad. |
| 3.3 | JP textual, «no todo documento tiene por que ser trackeado por completo» (27-11-2026, J-070). J-071 permite además guardar un documento entero por nodos. C-127, C-129, P-014. | Igual a §5.3 y al fin primario de §6.2, K-027, K-091, K-129. | **Hoy**, para las partes seleccionadas mediante campos y anclas de símbolos, CAP-010, CAP-057, CAP-058. Exigir una copia íntegra para vigilar una función excluiría ese caso. La persistencia opcional de documentos enteros por nodos es futura. |
| 4.1 | Contrato C-029, C-064, C-066, C-067, C-168. Paráfrasis K-060. A-001 y C-039 distinguen una huella ausente de un valor sin cambios. | Igual a la función de la huella en §3.3, K-016. | **Hoy.** CAP-010 a CAP-012 separan huellas del texto, campos y contrato. CAP-057 distingue cuerpo y docstring. Una variación de formato no basta para declarar cambiado el valor de un campo. |
| 4.2 | Paráfrasis del núcleo K-011, K-012, K-069, K-092 y contrato C-092, C-126. A-034, P-034. | Igual a §2.4 y §2.41. | **Tiene que ser.** CAP-011 y CAP-048 ya acotan recálculos. Una comprobación a pedido detecta cambios en anclas (CAP-058), pero la revisión de todo lo afectado por cambios externos sigue pendiente. |
| 4.3 | JP textual, «la wea es siempre no perder datos (salvo que sea explicito) y explicitar todo» (26-11-2026, J-055). La opción de borrar y marcar está registrada en la misma ficha, P-061, K-101, K-124. | Igual a §2.4 sobre la pérdida de soporte. La decisión de aceptar el borrado solicitado es propia de sldb. | **Tiene que ser.** CAP-014, CAP-026 y CAP-029 ya informan fallos o impiden pérdidas en algunas escrituras. CAP-025 ofrece borrar, pero falta la garantía de que todos los dependientes sobrevivan marcados. |
| 4.4 | Paráfrasis del principio del dueño en C-026, C-166, C-206. A-016, C-180. | Propio de sldb. | **Hoy**, como dos clases de verificación, CAP-006, CAP-033, CAP-048. La forma de una referencia se comprueba en el documento, su vigencia se comprueba contra el destino. La cobertura de las rutas de escritura pertenece a 5.3. |
| 4.5 | Decisión atribuida al dueño en el ADR del 19-10-2026, C-157, C-159 y C-160. | Afín a §2.4 sobre la pérdida visible de soporte. La distinción operativa entre alerta y error es propia de sldb. | **Hoy** en la comprobación de anclas. Si la función sigue presente pero cambió su cuerpo, corresponde un aviso para revisar la afirmación. Un documento que viola su contrato produce un error (CAP-014, CAP-058). |
| 5.1 | JP textual, «lo genérico de una DB obviamente va en sldb; deskops, specIR y todo el resto son plugins» (26-11-2026, J-036). J-065, C-006, C-008, C-072, C-103, P-015 a P-017, A-016. | Propio de sldb. | **Tiene que ser.** CAP-048 ya evalúa reglas de los consumidores. Las notaciones de dominio siguen en el producto (CAP-050, C-105) y el contrato cuenta rutas propias incrustadas en código genérico (C-016). |
| 5.2 | Paráfrasis de JP J-011, J-074, contrato C-019, C-020, C-124, P-064. | Propio de sldb, afín a la base independiente de K-082. | **Tiene que ser.** El mapa de capacidades registra un ciclo de 23 ejes. Leer un árbol puede ser una operación interior, pero validar ese árbol contra el modelo requiere otra operación que llame a la primera. |
| 5.3 | Paráfrasis J-011 y decisión registrada en J-016, contrato C-024, C-112, C-124, P-059, P-065, A-008. | Propio de sldb. | **Tiene que ser.** CAP-026, CAP-033 y CAP-048 ofrecen las piezas. El diagnóstico de la wiki muestra que `docs update` se salta las reglas de escritura. Una interfaz que presenta el cambio como válido sin ellas infringe el principio. |
| 5.4 | Paráfrasis de JP J-054, J-078, contrato C-049, C-180, P-062, A-017. | Propio de sldb, afín a tratar instrucciones como datos (§7.1, K-035). | **Tiene que ser.** Reglas, relaciones y vistas ya se pueden declarar (CAP-040, CAP-048, CAP-049). Una transición suelta que ningún documento de máquina de estados gobierna sigue fuera del mecanismo decidido. |
| 5.5 | Contrato C-007, C-008, C-010, C-011 y P-039, P-040. | Propio de sldb. | **Tiene que ser** como criterio para toda función del producto. CAP-061 y CAP-062 muestran la autoaplicación sobre símbolos y comandos del repo. El contrato deja a juicio humano si cada función tiene uso propio. |

### Fichas incorporadas en la revisión de cobertura

Cada fila precisa qué aporta la ficha a una sola proposición del núcleo. Cuando la fuente reúne una idea general y una elección técnica, se indica el alcance de la incorporación. La revisión cuenta los identificadores literales, incluidos los que antes solo quedaban comprendidos en un rango.

| Ficha | Principio | Aporte y alcance |
|---|---|---|
| A-006 | §5.3 | Al guardar, el servidor delega en el modelo y comunica al cliente qué capacidad falta. |
| A-012 | §2.2 | El campo pertenece a la sección que lo contiene aunque se desplace la línea renderizada. Una atribución ambigua se rechaza. |
| A-019 | §5.4 | Carpetas y documentos semilla ejemplifican una configuración inicial consultable como datos. |
| A-027 | §3.1 | Registrar metadatos sobre un Markdown conserva la autoridad del archivo sobre su texto. |
| A-031 | §1.3 | La composición necesita reconocer los límites y el papel de cada parte para enlazarlas. |
| C-025 | §5.2 | Consultar permisos en un estado global haría depender la lectura interior de políticas externas. |
| C-050 | §5.1 | El estándar que interpreta el renderizador se declara en specIR. La decisión de mover esas declaraciones sigue pendiente de ejecución. |
| C-051 | §5.3 | La API concentra la operación que antes podía quedar en pron. FastMCP es la elección de transporte. |
| C-053 | §5.1 | Pedir en sldb una capacidad reutilizable evita implementarla con reglas particulares del consumidor. El inbox es el canal elegido. |
| C-079 | §3.2 | El índice se puede reconstruir aunque también se versione. |
| C-089 | §2.5 | Consultar documentos y sus relaciones pasó a ser responsabilidad de un solo producto al absorber KGDB. |
| C-091 | §2.5 | Distingue una pregunta sobre lo escrito en un documento de otra cuya respuesta exige recorrer varios. |
| C-094 | §5.3 | La lectura de documentos y grafo tiene que estar disponible sin adoptar el vocabulario de pron. |
| C-096 | §2.5 | El corpus permite responder qué implican sus documentos entre sí. El ADR acota así qué preguntas de grafo pertenecen al producto. |
| C-099 | §3.1 | Para un artefacto autorado, corregir el documento legible modifica la fuente que respalda el registro del grafo. |
| C-100 | §5.3 | El archivo de pron deja a agentes e interfaces la misma puerta de operaciones del store. |
| C-101 | §5.3 | Validar tipo, cardinalidad y condición antes de guardar una relación concreta qué debe abarcar la operación completa. |
| C-104 | §5.1 | Una rama de código por estándar introduciría contenido de dominio en el resolvedor genérico. |
| C-110 | §5.3 | Declarar una operación una vez permite que sus clientes compartan su comportamiento. Sustituir el servidor HTTP es la migración prevista. |
| C-114 | §5.3 | Un agente conversacional que usa MCP también debe pasar por la operación común del store. |
| C-130 | §4.2 | El árbol de Merkle acota dónde buscar una mutación. La ficha conserva la etiqueta de abierto de su fuente. |
| C-132 | §5.2 | Declarar un modelo y validar un documento contra él pertenecen a niveles distintos de dependencia. |
| C-141 | §1.3 | Una huella del nodo o un vínculo al blob de origen son ejemplos de propiedades de una parte. |
| C-143 | §1.3 | Absorber los objetos existentes exige poder mostrar con qué nodos, contenidos y relaciones se expresa cada uno. |
| C-150 | §3.2 | Una arista inferida por contención se vuelve a obtener de la fuente. Esta lectura procede de un borrador. |
| C-156 | §4.1 | Las huellas separadas de cuerpo y docstring permiten averiguar cuál de los dos cambió. |
| C-157 | §4.5 | Un estado cambiado avisa que se debe releer el soporte aun cuando la fuente siga siendo válida. |
| C-159 | §4.5 | Distingue el movimiento de la fuente de una violación del contrato. |
| C-160 | §4.5 | El aviso de cambio debe llegar a quien consulta. El texto, la anotación de CI y el resumen son canales concretos. |
| C-161 | §2.4 | El modelo de anclaje guarda la observación y su procedencia, información que el alias léxico de pron no lleva. |
| C-170 | §2.4 | Resolver el alias heredado de pron permite localizar el término. Comprobar su soporte exige el ancla verificable. |
| C-173 | §3.1 | Los niveles condicionan cómo interpretar una mutación. La exigencia de una versión nueva se refiere al nivel de fuente cruda. |
| C-174 | §3.1 | El sello del documento identifica quién lo escribió incluso cuando otra persona hizo el commit. |
| C-178 | §3.1 | Separar hallazgo e interpretación permite aplicar la autoridad declarada por documento, modelo o store. |
| C-179 | §4.5 | Una ausencia o una violación se distingue de un desplazamiento válido del soporte. La ficha enumera los valores por defecto. |
| C-207 | §3.2 | El estado actual de un ancla se obtiene al contrastarla con su destino. Escribirlo como declaración le daría autoridad indebida. |
| C-210 | §5.1 | Trasladar el flujo operacional a deskops anticipa la frontera de dominio. La caracterización del núcleo solo por Markdown quedó limitada por C-002. |
| C-212 | §3.1 | El lector de código aporta hechos al grafo sin convertir el frontmatter de la docstring en un segundo registro de relaciones. |
| J-006 | §5.1 | Identifica deskops y specIR como los dos casos concretos de plugins. |
| J-035 | §5.4 | Una máquina declarada como documento permite consultar el grafo que gobierna sus transiciones. |
| J-037 | §5.1 | La prueba de si cualquier store podría usar un mecanismo es una generalización del agente a partir de J-036. |
| J-041 | §5.5 | Usar documentos del store para producir la propia wiki es un caso previsto de autoaplicación. |
| J-042 | §5.5 | Mapear la wiki del spec a sldb somete la documentación del producto a su propio modelo. |
| J-045 | §4.3 | Remite a kimun para el borrado de un tag. La decisión de conservar y marcar los dependientes está en J-055. |
| J-059 | §5.2 | Ordenar también el repo por anillos haría visible una dependencia hacia afuera. El mapa físico es una aplicación del principio. |
| J-062 | §5.1 | Pedir un contrato de plugins precisa la frontera entre la extensión y el mecanismo que expone sldb. |
| K-005 | §2.3 | Una correspondencia justificada permite pasar entre contextos que organizan sus términos en jerarquías distintas. |
| K-013 | §2.3 | Distinguir signo y símbolo impide deducir equivalencia semántica solo de que dos cadenas sean iguales. |
| K-031 | §3.3 | El fin primario del store es conservar conocimiento propio y vínculos de verificación. La exclusión de copias de respaldo en kimun no cierra el caso de J-071. |
| K-037 | §1.1 | Reconocer estructura a cualquier escala extiende la unidad de trabajo más allá del Markdown completo. La retirada del retorno exacto concierne a kimun v2. |
| K-038 | §2.3 | Varios signos pueden remitir al mismo símbolo mediante árboles distintos. No se deduce que dos marcas deban compartir id. |
| K-044 | §3.1 | Distinguir derivación determinista, salida de motor y declaración de una persona permite atribuir a cada resultado su procedencia. |
| K-045 | §4.3 | Conservar una región opaca evita destruir material al que el sistema solo puede asociar evidencia. |
| K-047 | §4.2 | Un ancla desplazada o huérfana debe provocar revisión. Registrar cada evento en S es la solución de kimun. |
| K-049 | §4.2 | Detectar mutaciones de topología explica por qué el seguimiento se extiende a las dependencias. |
| K-052 | §2.4 | Distingue la comprobación de vigencia de lo marcado y la comprobación adicional que exigiría marcar resultados de ejecución. |
| K-054 | §1.3 | Las relaciones jerárquicas, horizontales y recursivas dan usos distintos al mismo nodo. Su identidad positiva sigue abierta para sldb. |
| K-058 | §2.4 | Distingue observar un soporte de formular el hecho que se pretende sostener con él. |
| K-059 | §1.3 | Relacionar hechos que a su vez son relaciones ilustra la recursión del grafo de kimun. |
| K-067 | §2.3 | La relación entre dos términos tiene propiedades que dependen del contexto. La notación ternaria es la elegida por kimun. |
| K-070 | §3.3 | Poder analizar toda la estructura permite elegir exactamente qué parte se sigue. No obliga a registrar cada nodo. |
| K-076 | §4.2 | Un árbol transversal permite limitar la revisión al dominio afectado aunque abarque varios documentos. |
| K-077 | §4.1 | La compresión puede cambiar sin alterar el hecho que se compara. Los ids canónicos son el mecanismo de kimun para distinguir esas dos variaciones. |
| K-079 | §3.2 | Separar caché, registro estable y conocimiento expresa cuáles datos se pueden descartar. No exige tres almacenes físicos en sldb. |
| K-084 | §3.2 | Una estructura reconstruible por el mismo contrato puede verificarse aunque nunca se haya guardado el árbol completo. |
| K-090 | §3.1 | La dirección de la dependencia distingue el documento fuente de la expresión regenerable. |
| K-096 | §3.2 | Un índice de consulta se puede recalcular. Convertir un resultado en afirmación requiere una declaración nueva en kimun. |
| K-099 | §4.1 | Distingue qué puede responder una huella de las preguntas por contenido, id o semejanza. |
| K-100 | §4.1 | El uso de Merkle para observar mutaciones explica qué acredita el hash incluso con la identidad en disputa. |
| K-102 | §1.3 | La recursión permite que varias dimensiones converjan en el nodo sin exigir un ciclo de vida independiente por dimensión. |
| K-105 | §2.4 | Un ancla conecta con la fuente al ingerir o proyectar. Si ese vínculo se rompe, deja de respaldar la afirmación. |
| K-107 | §2.3 | En Matrix, dos fuentes conservan sus contextos hasta que se declara una correspondencia. Es un antecedente citado, no palabra de JP. |
| K-115 | §1.2 | Clasificar una parte por formato y por función muestra por qué el modelo puede describir varios ejes de la estructura. |
| K-116 | §2.4 | Distingue la ficha direccionable de la parte estructural que la respalda. |
| K-117 | §3.1 | Sitúa el contenido de la fuente en el documento y la abstracción en el grafo. Autoindexar Lisp es la realización particular de kimun. |
| K-118 | §2.4 | Una ficha puede existir sin ancla. La obligación de aportar una observación surge al atribuirle respaldo en una fuente. |
| K-119 | §1.2 | Observar una fuente ajena sin exigirle cambios precisa por qué debe poder recibirse antes de imponerle un modelo. |
| K-120 | §3.3 | Se puede marcar una parte sin ingerir el documento completo. La distribución de lectores y generadores entre componentes pertenece al diseño de kimun. |
| K-122 | §3.1 | Indexar una ficha en el documento del spec conserva una sola fuente autorada para esa afirmación. |
| K-127 | §1.3 | Clase, contexto y tipo pueden expresarse mediante marcas que relacionan nodos. No se impone el mismo nombre a esas marcas. |
| K-128 | §3.3 | Una declaración puede existir en disco antes de que se la elija para seguimiento. |
| K-130 | §3.1 | Para afirmar algo sobre código externo hay que poder volver al código. Git es el sensor propuesto para archivos no ingeridos. |
| K-131 | §1.2 | Una misma declaración sirve para indexar varias estructuras de una familia. Comprimirla mediante homoiconicidad es la opción de kimun. |
| K-135 | §1.1 | Mantener el lector de Python ilustra que el árbol común debe admitir código. La ficha escoge tree-sitter para kimun. |
| K-138 | §2.5 | Sitúa los predicados del grafo entre las capacidades que hay que entender al incorporar KGDB. |
| K-142 | §1.1 | La bitácora conserva la exigencia de tratar código y texto desde su árbol. La elección de Clojure pertenece a kimun. |
| K-146 | §2.3 | La distancia entre el texto y la proposición que expresa obliga a interpretar los hechos por sus relaciones en contexto. |
| K-147 | §3.3 | El README distingue vigilar el archivo entero de seguir únicamente partes ancladas dentro de él. |
| K-155 | §5.4 | Poder proyectar y auditar el modelo exige hacer visible su declaración dentro de la estructura sobre la que se opera. |
| K-160 | §3.1 | Tratar el grafo extraído como proyección mantiene la autoridad de los documentos sobre los hechos que se derivan de ellos. |
| P-003 | §1.1 | La definición corregida en la propuesta es el antecedente de la identidad que pasó al contrato. |
| P-005 | §5.5 | Describir el código propio ejercita selfdoc. El adaptador que puede describir otro repo pertenece al producto. |
| P-008 | §3.2 | Si la proyección discrepa de los datos que la determinan, hay que poder diagnosticar y reconstruir lo derivado. La equivalencia de las tres caras que presupone el manual queda discutida. |
| P-011 | §1.3 | Distingue las partes de un texto, su significado y las relaciones que los conectan. La ficha no identifica al hablante y la enumeración de tres superficies no es norma. |
| P-016 | §5.1 | Los conceptos de un flujo de trabajo se declaran en los modelos del consumidor. |
| P-020 | §3.1 | Un archivo Markdown autorado conserva autoridad sobre su texto aunque el store mantenga un índice. |
| P-021 | §3.1 | La dirección lleva al valor escrito en el Markdown autorado. Resolverla no convierte el índice en dueño del texto. |
| P-022 | §2.2 | Leer o cambiar un campo por dirección es un ejemplo de operación sobre la parte. La expresión «dueño del archivo» sigue en tensión con las ediciones externas de C-126. |
| P-029 | §5.3 | El editor propone el cambio de datos y delega en sldb la reescritura y su verificación. |
| P-030 | §4.3 | Una escritura concurrente en conflicto debe dejar visible el desacuerdo antes de sobrescribir el trabajo ajeno. |
| P-031 | §5.1 | Un consumidor puede reutilizar composición e índice inverso porque esas operaciones ya son genéricas. |
| P-036 | §2.4 | Exportar un documento al grafo debe conservar el camino de vuelta al texto autorado que aporta la evidencia. |
| P-055 | §1.4 | El render permite volver a trabajar sobre la superficie desde el significado. Los cuatro ejes y su conteo son la clasificación del agente. |
| P-063 | §2.6 | Extiende las operaciones básicas a las aristas y distingue navegar desde una parte de operar sobre todo el store. |
| P-068 | §3.2 | Recalcular un hecho derivado preserva su dependencia de la fuente. La prohibición absoluta de persistirlo discrepa con versionar índices en C-079. |
| P-072 | §1.4 | Reúne la futura escritura de código con el trabajo sobre documentos sin modelo. El plazo para Postgres es un requisito aparte de persistencia. |
| P-076 | §5.1 | Distingue notaciones de specIR y mecanismo de sldb. El cierre de pron y la elección del servidor son decisiones de integración. |
| P-077 | §5.3 | Proponer y aplicar cambios desde dos editores ilustra la operación común. XState es una opción para el cliente. |
| P-079 | §5.3 | Si el consumidor tiene que leer índices internos, puede faltar una operación pública de lectura. |
| P-084 | §5.1 | Los dos cruces conocidos con rutas de este repo muestran dónde el producto todavía depende de su instancia. |
| P-087 | §4.5 | El resultado de la operación debe comunicar el hallazgo. La correspondencia exacta entre exit y ok es propia del protocolo. |
| P-088 | §3.1 | Al regenerar un registro se conservan los campos del autor y se distingue una explicación ausente de una inferida. |
| P-089 | §4.1 | Una huella de los datos de un contrato permite compararlos, pero no demuestra que se haya analizado su lógica. |

## Prueba de lectura de las 17 páginas de objeto

| Páginas | Qué permite decidir la taxonomía |
|---|---|
| Store, documento, modelo y campo de modelo | 1.1 y 1.2 permiten describir una fuente sin registrarla bajo un modelo. 3.2 permite reconstruir el índice del store. 4.4 ubica la comprobación de un campo en el modelo cuando lo hay. |
| Sección, valor en un documento y ancla | 2.2 obliga a distinguir la parte concreta. 2.4 exige evidencia de lo observado. Una dirección como «tercer ítem» puede seguir resolviendo tras una inserción y llevar a otro valor. Sirve para navegar en la versión actual, pero por sí sola no verifica el ancla anterior. |
| Arista estructural, contención y composición, arista autorada y tipo de relación | 1.3 permite expresar las cuatro con partes y relaciones. 3.1 obliga a decir de dónde sale cada arista antes de ofrecer borrarla. Sobrescribir el índice de una arista derivada deja intacta la fuente que la volverá a producir. |
| Tag, padre semántico, equivalencia semántica y asignación de tag | 2.3 exige declarar qué relación semántica se está afirmando. 3.2 rechaza un diseño en que borrar una caché destruya la única constancia de quién es padre de quién. |
| Enlace en el texto y arista de enlace entre stores | 1.3 reconoce ambas como relaciones. 3.1 exige conservar cuál fue declarada en el texto y cuál en el store. Consultar el índice y editar la declaración son operaciones distintas. |

Esta prueba cubre las familias de objetos sin decidir cuestiones que las fichas dejan abiertas, como la simetría de una equivalencia o qué hacer al renombrar un tipo de relación. [Decisión y preguntas por objeto](../../decisiones/el-kernel-sigue-la-logica-de-kimun.md)

## Qué queda fuera y por qué

- **Candidatos que solo puedo proponer como agente.** Aplicar a toda consulta de sldb la obligación de recorrer la justificación, señalar contradicciones y devolver los candidatos cuando haya ambigüedad decidiría un caso real: un buscador no podría convertir semejanza en una afirmación verificada. Es la lógica de kimun §4, §4.3 y §4.4 (K-019, K-022, K-023, K-095), con apoyo parcial en P-024, P-067, A-018 y CAP-048. Falta confirmar ese alcance para sldb. También falta confirmación para exigir que toda consulta preserve el estado autorado (C-081, C-163, A-024, P-090) y para extender el historial sin reescritura de kimun §6.4 (K-033) a cada operación de sldb (C-077, C-086).
- **Mecanismos con una razón ya representada.** Merkle, un hash de contrato y los conjuntos de nodos modificados realizan 4.1 y 4.2 (J-080, C-063, CAP-011, CAP-048). Transacciones, deshacer y rechazo de reescrituras con pérdida realizan 4.3 (A-021, A-022, A-025, CAP-026, CAP-029, CAP-030). El número de anillos, los nombres de los verbos, FastMCP, los permisos y el editor son decisiones para realizar 5.2 y 5.3 (J-003, J-010, J-016, C-055, C-109, C-198). Pueden cambiar conservando la obligación.
- **Decisiones de arquitectura o de calendario.** El motor debe hacerse cargo del grafo entero y sldb debe poder correr sobre Postgres (J-022, J-068, J-075, J-085). Elegir extensión o exigir Postgres en un solo repo sigue abierto. La secuencia de hooks, alertas, daemon y agente (J-038, J-039, P-073, P-074), la migración de las transiciones (J-078) y el patrón de plugins (J-079) tienen estado propio en el inventario de futuro. La autonomía de cada etapa es una lectura del agente en J-039. Tampoco la decisión de seguir la lógica de kimun obliga a usar Clojure en este refactor (K-034, J-047, J-053).
- **Reglas para construir y evaluar el repo.** Una prueba que pueda fallar, una puerta antes de reparar y un segundo caso antes de afirmar generalidad ayudan a comprobar esta lista (A-002, P-038, P-043 a P-051). Límites de líneas, estructura de tests, comprobaciones de imports y el procedimiento de merge sirven al desarrollo (C-042, C-044 a C-048, C-058, J-069). Ninguna de esas convenciones define el conocimiento que sldb representa.
- **Capacidades sin principio propio identificado.** La centralidad y la similitud estructural (CAP-043), el emparejamiento difuso con elementos de un diagrama (CAP-055), la bandeja del desk (CAP-073) y el banco de medición de la CLI (CAP-074) existen. Las fichas no dicen por qué abandonar *esa capacidad concreta* cambiaría la identidad de sldb. Lo mismo vale para elegir una métrica o un proveedor de embeddings (CAP-054, K-074). Tener un llamador o carecer de él tampoco decide la cuestión.
- **Principios con una capacidad todavía ausente.** La lectura de código no proporciona el árbol común ni la escritura de vuelta (1.1 y 1.4). No hay ancla al resultado de una ejecución (2.4), borrado general con marcado de dependientes (4.3) ni máquina declarada para toda transición (5.4). Son huecos distintos de disponer de la operación y omitirla en una cara, como ocurre en 5.3. [Capacidades](../fichas/capacidades.md) · [Defectos del spec](../../README.md) · [Futuro](../futuro.md)

### Fichas excluidas en la revisión de cobertura

| Ficha | Razón de la exclusión |
|---|---|
| A-003 | Distinguir diseño prometido de estado entregado sirve para auditar una tarea del desk. |
| A-007 | Continuar una vista tras fallar la importación de un modelo es una política de resultados parciales de esa vista. |
| A-023 | Permitir construir sin el repo hermano fija el umbral de fallo del CI al federar stores. |
| A-032 | Elegir una sola pregunta por diagrama orienta a quien diseña la vista y admite diagramas distintos sobre el mismo grafo. |
| C-009 | Clasificar un directorio prestado hace auditable el inventario de este repo, incluso si ningún usuario instala ese directorio. |
| C-014 | La declaración de congelamiento dificultaba decidir qué cambios aceptar en una fecha del proyecto. |
| C-018 | Reparar consumidores al final fija el orden de una migración de la API. |
| C-037 | Que un cambio pueda repararse dentro de una unidad mide si conviene extraerla. Una capa de dependencia puede cruzar varias de esas unidades. |
| C-047 | El aviso al descubrir otro store en una rama evita duplicar almacenes durante el trabajo con Git. |
| C-052 | Asignar el dibujo a graph_ui elige qué aplicación edita un diagrama concreto. |
| C-054 | La prueba de aceptación de paridad compara capacidades al retirar una herramienta. Deja libre el diseño posterior. |
| C-056 | Eliminar carpetas de compatibilidad expresa una política de mantenimiento de este árbol de código. |
| C-060 | La legibilidad del diagrama de componentes dispara una revisión del código. No determina qué datos debe representar el sistema. |
| C-082 | La amplificación de escrituras en shards resulta del formato de persistencia elegido. |
| C-095 | Elegir por defecto aristas autoradas en un análisis es una política de consulta que el usuario puede variar. |
| C-097 | Adoptar networkx es una enmienda a la elección de biblioteca del motor. |
| C-108 | La ausencia de taxonomía de comandos es el diagnóstico de JP sobre la interfaz de ese momento. |
| C-111 | Un contrato común para el editor de texto y el de grafos organiza las aplicaciones cliente. El contrato concreto de edición sigue siendo una decisión de superficie. |
| C-123 | Poder migrar los ids existentes libera el diseño de una restricción de compatibilidad. La identidad positiva queda abierta. |
| C-133 | Delimita el refactor actual a los formatos de sldb y posterga el traslado del kernel. |
| C-138 | Las dos formulaciones del store, como clase de grafos y como formas de Clojure, quedaron en tensión en J-049 y J-050. |
| C-172 | Asignar agente, tiempo cero y autoridad generada a un documento antiguo sin sello es una convención de compatibilidad. |
| C-194 | Congelar nombre, versión e ids protege un contrato de exportación ya consumido. Entra en tensión con la libertad de migrar ids de C-123. |
| C-203 | Extraer un store publicable y agnóstico al documento era un borrador sobre el reparto de paquetes. |
| C-205 | Archivar una rama de reescritura describe el destino de ese experimento con Rust y Clojure. |
| J-001 | La revisión pendiente del modelo justificaba posponer la implementación en aquella sesión. |
| J-002 | Ordena entender el modelo antes de ortogonalizar operaciones y elegir transporte. Es una secuencia de diseño. |
| J-008 | Elegir CLI para specIR fue una decisión de integración que J-061 dejó sin efecto. |
| J-009 | La prohibición de ejecutar trabajo correspondía a la fase en que solo se documentaban tareas. |
| J-012 | La primera tabla de anillos era una asignación del agente pendiente de cierre. |
| J-013 | Volver el ADR a borrador retira la aprobación de la gramática concreta. |
| J-017 | La revisión previa de la taxonomía era una condición para iniciar el rediseño de comandos. |
| J-018 | JP pidió contexto sobre tomar una transición. No decidió si merecía un verbo propio. |
| J-019 | Arreglar el spec antes del ADR ordena dos entregables del patrón de plugins. |
| J-020 | Exigir que el montaje de FastMCP se pruebe antes de incluirlo en el ADR regula qué evidencia admite ese documento. |
| J-021 | Preparar la llegada de kimun orienta la elección del motor sin exigir una tecnología determinada. |
| J-023 | Los hooks como posible sustituto del daemon eran una hipótesis previa al diseño por etapas de J-038. |
| J-024 | JP rechazó la formulación sobre invalidación. De su rechazo no se deduce cuándo invalidar un índice. |
| J-025 | Quedó por decidir si cambiar ids antes o después del almacén del motor. |
| J-026 | Diferir ocho vistas de deskops compromete el calendario del plugin. |
| J-027 | Posponer 0.1.13 para esperar a 0.2 es una decisión de publicación. |
| J-029 | El bloqueo de escrituras sobre rutas seguidas debe esperar al core. La ficha fija su oportunidad. |
| J-030 | Descartar la pregunta sobre AST intermedio y clases anidadas no elige una representación. |
| J-031 | Asigna a specIR la decisión sobre una aplicación de interfaz concreta. |
| J-032 | Volver al spec antes de planes y ADR ordena el trabajo de esa ronda. |
| J-033 | Es una conjetura del agente acerca del documento al que JP llamaba spec, aclarada en J-034. |
| J-034 | Identifica el spec de producto que faltaba escribir y su alcance editorial. |
| J-040 | El plugin que compilaría contexto y estado para el agente pertenece a una etapa aún sin especificar. |
| J-043 | Autoriza una forma de repartir la redacción inicial de la wiki. |
| J-044 | Indica en qué desk abrir las tareas del spec. |
| J-046 | Evaluar kimun como core abre una decisión posterior y suspende otra. No aprueba una migración. |
| J-050 | Corrige el sentido abstracto de «clase de grafos» de J-049 en una discusión sobre Clojure. No define por sí sola el store de sldb. |
| J-058 | JP plantea como hipótesis que romper fronteras explique el código sin uso. La correlación no demuestra la causa. |
| J-063 | Eliminar los verbos de deskops sin convivencia decide cómo y cuándo hacer el corte del consumidor. |
| J-064 | Asigna el panel y la edición de documentos a un editor concreto en el reparto con graph_ui. |
| J-073 | Pide destilar el núcleo para juzgar el spec. Define la finalidad de esta revisión. |
| J-081 | Se retiró una pregunta sobre nombres de operaciones sin decidir sus nombres. |
| J-082 | Enumera las decisiones que JP aplazó, entre ellas la versión y la evaluación de kimun. |
| J-083 | Sitúa la relectura de las páginas de objeto después del núcleo conceptual. |
| J-084 | Aprueba el método de extracción. Las proposiciones que resulten requieren su propia revisión. |
| K-001 | Define la prueba para admitir un principio en el núcleo de kimun. Es el criterio de selección de esta taxonomía. |
| K-009 | En kimun, el conocimiento puede incorporar principios recibidos por instrucción. El contrato de sldb no fija cómo una instrucción adquiere ese rango. |
| K-017 | D0 es el cierre que el concilio dio a la identidad en S y M de kimun. Sigue en disputa trasladarlo al documento de sldb. |
| K-020 | La clasificación del sentido previa a evaluar verdad pertenece a la lógica de G. sldb no ha adoptado esas tres categorías. |
| K-036 | Retira dos definiciones de identidad de textos anteriores. La definición positiva sigue disputada en las fuentes. |
| K-039 | El pool único es una opción de almacenamiento de kimun en tensión con sus descripciones por capas. |
| K-041 | Exigir una revisión con actor, motor y transacción por cada mutación supera la historia entre commits que sldb acepta perder en C-086. |
| K-048 | Retira cuatro compromisos de kimun v1, incluida la vuelta exacta. No determina cuál conserva sldb al editar una fuente. |
| K-050 | La continuidad a través de cambios queda exigida en kimun, pero la ficha excluye tanto el hash como la posición sin elegir un identificador de sldb. |
| K-051 | Declara pendiente la representación de la identidad. No autoriza escoger UUID ni direcciones por contenido. |
| K-053 | Posponer la lógica de G hasta resolver S y M fija la etapa de investigación de kimun. |
| K-055 | Diseñar las unidades para LLM y embeddings continuos responde a una decisión de kimun sobre recuperación semántica. |
| K-056 | Retira la propuesta de dotar a cada unidad de un ciclo autopoiético. Ese ciclo no aparece en la identidad de sldb. |
| K-057 | El latido asíncrono propuesto aún carece de contrato operativo y no condiciona la revisión a pedido. |
| K-061 | Identifica al concilio como autor de las reglas de continuidad. Atribuir esas reglas a JP cambiaría su autoridad. |
| K-062 | Fija precedencia entre versiones de documentos de kimun para leer sus desacuerdos. |
| K-064 | Atribuye P1–P15 al dueño. Es evidencia de autoría y no hace aplicable a sldb cada desarrollo del documento. |
| K-065 | Evaluar un mundo simbólico con principios ingresados como instrucciones o fuentes es la definición de G en kimun. Las reglas del store no bastan para probar ese alcance. |
| K-068 | Señalar contradicción y exigir desambiguación es norma de kimun. Extenderla a toda consulta de sldb sigue como candidato de agente. |
| K-071 | La trazabilidad de toda respuesta es aspiración de la etapa G. En sldb hay explicación de reglas, sin prueba de una garantía general. |
| K-075 | Hacer funcionar la capa S primero pauta las etapas de construcción de kimun. |
| K-078 | El modelo multilingüe y la verbalización de triples eligen cómo construir embeddings, algo reemplazable sin cambiar el anclaje. |
| K-089 | La definición de azúcar distingue nodos sin anclas y fórmulas de generación. Depende de los modelos de lectura y generación de kimun. |
| K-093 | Rechaza tratar semejanza o salida de LLM como verdad automática. Falta confirmar el régimen de verificación para toda afirmación en sldb. |
| K-094 | La separación entre sentido y verdad orienta G, cuya interpretación de soporte sigue en discusión. |
| K-098 | Distribuir coordinación y evaluación entre kimun y Matrix define un contrato entre esos motores. |
| K-109 | Tratar una observación nueva como la misma unidad y cerrar con actor y evidencia depende del contrato D0 del concilio. |
| K-110 | Acuñar linajes al copiar, dividir o fusionar presupone la identidad estable que sldb aún discute. |
| K-121 | Usar la legibilidad del grafo del código para detectar fronteras duplicadas es una heurística de refactor. |
| K-132 | Distinguir código comprimido de código explícito decide la organización de cachés en la implementación de kimun. |
| K-133 | Usar Git y aplazar su reimplementación ordena dos trabajos con alcances distintos. |
| K-134 | Suspender paridad con v1 permite retirar código recuperable desde Git durante esa migración. |
| K-136 | Ingerir deskops es una prueba de aceptación del futuro núcleo de kimun. |
| K-137 | Repartir trabajo entre kimun y adaptadores Python o SDK depende del coste de esa migración. |
| K-140 | Identifica el nombre del producto publicado y la finalidad de otro repo. No describe una operación del producto. |
| K-141 | Pospone el wrapper Python hasta probar el reemplazo del núcleo, todavía diferido en sldb. |
| K-143 | Rechazar AtomDoc en kimun presupone que todo documento tiene clase. Esa premisa sigue enfrentada a C-125. |
| K-149 | Jerarquiza fuentes de kimun. Sirve para evaluar testimonios, sin decidir qué estructura admite el producto. |
| K-150 | Registra la postergación de rehacer Git y el reemplazo de una lectura del desk como fuente. |
| K-151 | Distribuye lenguajes de implementación de kimun y sus plugins. La portabilidad del principio impide exigir Clojure en sldb. |
| K-152 | El congelamiento previsto para sldb v1 discrepa con la actividad posterior de main registrada por C-015. |
| K-156 | Los cinco conceptos supervivientes y la supresión de la maquinaria del store son una lectura del coordinador sin confirmación de JP. |
| K-158 | Omitir el valor incomplete al portar predicados es una propuesta del coordinador sobre la lógica de consulta. |
| K-163 | La ficha dice que hubo un malentendido sobre identidad de clases pero no conserva la aclaración del dueño. |
| P-007 | Define documento, base y grafo como tres proyecciones equivalentes sin original. Esa equiparación está en conflicto con la autoridad por origen de §3.1. |
| P-009 | La afirmación del manual de que no hay fuente y salida impide distinguir la documentación generada de la fuente de código que la sostiene. |
| P-010 | El borrador hace depender las tres representaciones de un contrato de modelo único. Sigue en tensión con admitir la fuente antes del modelo. |
| P-012 | Al tratar toda ancla como un documento de dominio, el borrador omite la verificación de soporte que C-154 atribuye al producto. |
| P-018 | Distribuir el cómo en código y el porqué en documentación orienta al autor del workspace. sldb también representa fuentes organizadas de otra manera. |
| P-019 | Asignar a Git la historia durable concreta la persistencia del pasado. No resuelve qué información se pierde entre commits. |
| P-023 | Describe la estabilidad desigual de las direcciones actuales. Tomar la posición como contrato de continuidad chocaría con J-057. |
| P-028 | Autoriza cambiar los ids durante la migración sin fijar cómo reconocer una unidad después. |
| P-033 | Congelar una composición por consulta es una condición propuesta para una función que la propia ficha deja en futuro. |
| P-035 | Exigir descripción en cada Field es una regla de autoría de los modelos actuales. |
| P-037 | Excluir dependencias de código del export semántico fija el límite de ese formato antiguo y está en tensión con la incorporación del grafo de proyecto. |
| P-041 | Prefiere un criterio de pertenencia a una lista de restos. Orienta la redacción del contrato de identidad. |
| P-042 | Declarar activo el repo corrige el relato del congelamiento en una fecha determinada. |
| P-044 | Rechazar puertas vacías sirve para evaluar chequeos del repo. No describe qué hace una consulta o una escritura. |
| P-045 | Un fallo permanente del integrador impide distinguir regresiones. Es un defecto del CI. |
| P-046 | Construir una prueba antes de reparar ordena el trabajo de mantenimiento. |
| P-047 | Pedir que la puerta rechace un caso antes admitido define el cierre de una fase del plan. |
| P-048 | Distinguir reglas de proceso que necesitan juicio evita presentar como automática una aprobación humana. |
| P-049 | Comprobar que exista el mecanismo anunciado sirve para auditar documentación técnica. |
| P-050 | Pedir un segundo caso es una prueba de generalidad. No determina por sí solo qué operaciones pertenecen a sldb. |
| P-052 | Poder extraer un módulo sin romper otros mide acoplamiento del código, independientemente de su tamaño. |
| P-056 | Reparar el cambio dentro de una unidad es una prueba propuesta para delimitar paquetes extraíbles. |
| P-069 | Bloquear la activación de tareas sin escape es una política del workflow de ese consumidor. |
| P-070 | Datalog estratificado y mundo cerrado son elecciones del lenguaje para compartir reglas con kimun. |
| P-091 | Elegir el store envolvente más cercano salvo selección expresa es una política de descubrimiento del entorno. |

## Contradicciones que esta taxonomía deja abiertas

| Asunto | Qué dicen las fichas y qué queda sin decidir |
|---|---|
| Continuidad de un documento o de una parte | C-119 y P-032 dan identidad a una posición, respectivamente estructural y semántica. C-145, K-108 a K-112 y J-056 hablan de un id acuñado al marcar. K-042 y K-153 identifican nodo y contenido, K-103 distingue contenido semántico y hash, y JP pide dejar de hablar de identidad en K-129. En J-057 JP rechaza la implementación por posición, pero la solución concreta es lectura del agente. Nombrar, comparar y decidir continuidad siguen siendo preguntas distintas. |
| Modelo y clase | C-030, C-062, A-028 y K-025, K-085 parten de documentos con modelo o clase. C-125, C-137 y J-051 admiten la fuente antes del modelo. K-026 y K-086 mantienen las instancias en su clase anterior cuando cambia el contrato, mientras CAP-065 admite promover un modelo modificado. No se establece aquí si clase, modelo registrado y familia estructural coinciden, ni qué cuenta como reclasificación. |
| Material no seleccionado e ida y vuelta | C-162 y P-086 tratan la sección ajena al modelo como error o declaración faltante. C-149 y K-087 la dejan en la fuente. C-001, C-028, C-113 y A-025 piden reversibilidad en distintos alcances. C-152, K-028, K-046 y K-088 separan lectura y generación y relajan la recuperación exacta. Queda abierta la obligación al editar una fuente frente a generar otra expresión. |
| Renombre con una sola coincidencia | C-158 y CAP-058 admiten reconectar automáticamente y avisar. C-148 y K-111 reservan declarar continuidad a un actor. La coincidencia única no decide qué conducta exigir. |
| Fuente, grafo y motor | K-040 da autoridad al conjunto de nodos. K-030, K-083 y K-139 la reparten por origen. P-007 y P-010 presentan documento, índice y grafo como tres proyecciones equivalentes sin original, mientras C-099 mantiene la autoridad del documento autorado. C-090 y C-195 describen el grafo como proyección. C-075 remite a la semántica de specYaml, C-193 atribuye a sldb la de los documentos seguidos. A-030 y P-085 reparten texto y grafo entre productos, mientras J-022 y P-071 asignan el grafo entero al motor. Ser dueño del recorrido no determina por sí solo quién puede afirmar un hecho. |
| Persistencia y marcas | K-080, K-081 y P-014 excluyen guardar el contenido de la fuente, J-071 y C-129 exigen poder guardar documentos enteros. K-125 describe el store como índice reconstruible, K-112 y K-113 necesitan conservar una marca que no se deduce del texto. J-049 dice que falta definir la persistencia y J-076 la da por definida. Sigue sin estar documentada una puerta común (C-128). |
| Modelos en distintos stores | C-070 identifica un único nodo global por nombre. J-015 y C-121 califican el modelo por su store dueño. C-069 y C-202 prevén herencia y uso local. El mismo nombre en dos stores es el caso que obliga a distinguir las reglas. |
| Historia y motivo de una escritura | C-093 y A-014 describen un journal, C-077, C-085 y A-015 delegan el pasado a git y aceptan pérdidas entre commits (C-086). C-087 y CAP-030 guardan los lotes para deshacerlos, mientras C-102 describe deshacer en memoria. K-164 registra que el motivo de reanclar dejó de guardarse. No hay una sola garantía de historia que cubra todos esos casos. |
| Evidencia, ejecución y verdad | A-017 y C-189 mandan incorporar como documento un hecho externo a una vista. J-067 permite anclar un resultado ejecutado. Falta delimitar quién lo produce y qué prueba. K-097 da autoridad máxima al humano, K-022 y K-145 distinguen registrar de verificar. K-021, K-144 y K-162 dejan en disputa si anclado o derivado expresa verdad o soporte. C-184 y C-185 dan respuesta booleana dentro de un store. No se adopta esa respuesta como lógica general de kimun. |
| Declaración y comportamiento observado | C-002 promete el núcleo común que CAP-002 y CAP-056 no muestran. C-080 y A-015 prometen caché descartable frente a los padres de tags de CAP-046. CAP-048 presenta las reglas como parte de toda escritura, pero la revisión de `docs update` encontró un camino que las omite. Son desacuerdos sobre el presente además de trabajo pendiente. [Diagnóstico](../../README.md) |

El borrado de aristas derivadas también queda abierto. P-063 incluye el borrado de cualquier arista entre las operaciones básicas, mientras C-150 dice que para borrar una arista estructural hay que cambiar la fuente de la que se deriva. Las fichas no fijan cómo se traduce la petición de borrar esa arista en una edición de origen.

Las correcciones que ya traen fecha y reemplazo quedan como historia de las fuentes: la definición restringida a Markdown (P-006, P-001, J-072), el acceso de specIR por CLI (J-007, J-060, J-061) y el retiro cancelado de la capa de aristas (A-005, C-204). No se usaron para cerrar ninguna de las preguntas de la tabla.
