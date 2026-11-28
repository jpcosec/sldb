# Fichas: palabras de JP y átomos del desk

Pasos 1 y 2 de `docs/spec/principios/metodologia.md`, grupo "palabras de JP y átomos". Extraídas el 2026-11-27 por un subagente. Solo extraen: no concluyen cuáles son los principios.

Todas las rutas son relativas a `/home/jp/proyectos/SLDB_1/`. Las líneas se comprobaron contra el archivo leído.

Convenciones:

- **Clase** de una ficha de JP: `textual de JP` (sus palabras entre comillas, tal como quedaron registradas), `paráfrasis de un agente` (un agente cuenta qué decidió JP, sin sus palabras) o `lectura de un agente` (interpretación del agente, sin confirmar o presentada como tal). Una ficha cuya cita mezcla un fragmento textual con paráfrasis se rotula `paráfrasis de un agente` y el fragmento textual se señala en la cita.
- En una ficha `paráfrasis` o `lectura`, la **Cita** es el texto del agente, no palabras de JP.
- El orden es cronológico por fecha; dentro de un mismo día sigue el orden del archivo fuente, porque los archivos no dan hora. Eso no prueba que el orden dentro del día sea el real.
- "Duda del extractor" marca lo que no pude resolver con las fuentes.
- La fecha de un átomo es la de su primer commit en git (solo lectura), no la de una decisión de JP.

## Inventario

### Orden 1: palabras de JP y lo que las registra

| Ruta | Fecha | Qué contiene | Orden |
|---|---|---|---|
| `sala/2026-11-25-planificacion/sldb.md` | 2026-11-25 a 2026-11-27 (modificado 2026-11-27 00:35) | Registro de la sesión de sldb con JP: ronda 1, respuesta al plan conjunto, anotaciones de JP sobre 18 decisiones (con citas), decisiones "tomadas de a una", precisiones de JP sobre kimun, respuestas del cierre del 27-11. Mezcla citas textuales, paráfrasis y lecturas del agente ("lectura mía, sin confirmar") | 1 (la fuente principal; el agente que lo escribe es una sesión de Claude) |
| `sala/2026-11-25-planificacion/sldb-decisiones-pendientes.md` | 2026-11-26 | Las 18 decisiones que se le pasaron a JP, con opciones y recomendaciones del agente. No tiene palabras de JP: sus anotaciones están en `sldb.md:397-421`. Útil para ver qué se le preguntó | 5 (preguntas del agente; no se carda) |
| `sala/2026-11-25-planificacion/specir.md` | 2026-11-25 y 26 | Respuestas de specIR. Citas de JP sobre librería o CLI (líneas 178-181, 274, 294-296, 320-325) | 1 en esas líneas; el resto es del agente de specIR |
| `sala/2026-11-25-planificacion/deskops.md` | 2026-11-25 y 26 | Decisiones de JP para deskops, relevantes a sldb: D8 (líneas 178-181) y D10 (413-418). Paráfrasis del agente de deskops | 1 en esas líneas (paráfrasis) |
| `sala/2026-11-25-planificacion/graph_ui.md` | 2026-11-26 | "Decisiones de JP (2026-11-26)" (181-183): graph_ui no edita documentos; los edita el editor de `sldb/surface`. Paráfrasis | 1 en esas líneas (paráfrasis) |
| `sala/2026-11-25-planificacion/patron-de-plugins.md` | 2026-11-26 | Pedido de JP (línea 3, textual) y "librería o CLI: abierto" (134, paráfrasis) | 1 en esas líneas |
| `sala/2026-11-25-planificacion/sldb-pedido-al-despacho.md` | 2026-11-26 | Pedidos del agente de sldb al despacho; cita a JP en 188 y "regla de JP" en 200 | 1 en esas líneas |
| `sala/2026-11-25-planificacion/plan-conjunto.md`, `00-coordinador.md`, `coordinador-brief.md`, `concilio-codex.md` | 2026-11-26 | Buscado "JP" y citas; solo reiteran lo anterior (plan-conjunto.md:119, 00-coordinador.md:105). No se carda nada nuevo | 5, salvo las líneas que repiten a JP |
| `sala/2026-11-25-planificacion/concilio-agy.md`, `robocop2.md`, `scion.md`, `marcado.md`, `deskops-conciliacion.md` | 2026-11-26 | Solo buscado "JP" por grep; ninguna cita de JP sobre sldb. Ver "Lo que no leí" | 5 |
| `sldb/desk/drawer/plans/spec-de-producto-de-sldb/README.md` | 2026-11-26/27 (borrador 0) | Portada del spec. Cada punto dice "JP (fecha)" o "lectura". Leído entero | 1 solo donde dice "JP" con fecha; el resto lectura del agente |
| `sldb/desk/drawer/plans/ejes-y-anillos-de-operaciones/README.md` | 2026-11-26 | "Registro de una revisión en curso con JP". Separa lo fijado por JP, lo que JP dio por bueno y lo sin confirmar. Leído entero | 1 en lo atribuido a JP; el resto lectura |
| `sldb/docs/spec/decisiones/el-kernel-sigue-la-logica-de-kimun.md` | 2026-11-26 | Decisión: la lógica del kernel es la de kimun. Resume lo que dijo JP y contesta preguntas abiertas con origen "dueño", "concilio", "equipo", "borrador" | 1 en "Qué fijó JP", "Qué precisó JP", "Tres correcciones"; 5 en la tabla (origen de cada fila) |
| `sldb/docs/spec/mecanismos/anillos.md` | 2026-11-27 | Reparto de anillos confirmado por JP ("demosle") | 1 en lo atribuido a JP; el reparto 0a/0b es del agente |
| `sldb/docs/spec/README.md` | 2026-11-26/27 | Portada de la wiki del spec; hallazgos al verificar contra el código; hipótesis de JP | 1 en "Hipótesis de JP" y "No perder datos"; el resto del agente |

### Orden 6: átomos

| Carpeta | Fecha | Qué contiene | Orden |
|---|---|---|---|
| `sldb/desk/atoms/` (124 archivos: 123 átomos y `tag-namespaces.yaml`) | 2026-09-28 a 2026-11-17 (primer commit) | Átomos con `five_wh_one_plus`. Conteo por tipo (123): `how` 66, `what` 43, `how_not` 7, `why` 3, `where` 3, `when` 1. Cada uno responde una pregunta; la respuesta está en la sección `## Answer`. Ninguno tiene campo de fecha propio | 6 |
| `sldb/docs/atoms/` (14 archivos `*.atom.md`) | 2026-05-26 a 2026-10-18 | Formato anterior: secciones "What It Is / Why It Matters / How It Works / When It Shows Up / Where It Lives / Who Uses It", sin campo `five_wh_one_plus`. Dos (`predicate-links`, `runtime-cache`) no siguen el formato entero. 13 de 14 traen "What It Is"; 11 traen "Why It Matters" | 6 |

Átomos de `desk/atoms/` carda aquí: los 3 `why`, los 7 `how_not`, 12 `what`, 1 `where` y 1 `when` que aclaran qué es algo o cómo debe ser, y 2 `how` (A-012 y A-013, con duda del extractor): 26 en total. Los demás (64 `how`, 31 `what`, 2 `where`) solo se cuentan.

## Fichas de JP

### J-001
- **Afirmación**: JP dijo que todavía no se puede empezar a implementar, porque falta revisar el modelo.
- **Cita**: «JP lo dijo en esta sesión: no estamos en condiciones de empezar a implementar; falta revisar el modelo.» (`sala/2026-11-25-planificacion/sldb.md:11-12`; el texto de la sesión es del 2026-11-25)
- **Clase**: paráfrasis de un agente
- **Fecha**: 2026-11-25
- **Tipo**: decisión
- **Razón dada**: ninguna
- **Reemplaza o es reemplazada por**: ninguna

### J-002
- **Afirmación**: El orden que JP fijó es entender el modelo, ortogonalizar y recién después la taxonomía y fastmcp.
- **Cita**: «El orden que JP fijó hoy es: entender el modelo, ortogonalizar, y recién ahí la taxonomía y fastmcp.» (`sala/2026-11-25-planificacion/sldb.md:14-15`)
- **Clase**: paráfrasis de un agente
- **Fecha**: 2026-11-25
- **Tipo**: decisión
- **Razón dada**: ninguna
- **Reemplaza o es reemplazada por**: J-032 lo reafirma el 2026-11-26 ("hay que volver al spec")

### J-003
- **Afirmación**: Los cuatro ejes para ortogonalizar las operaciones: crear/leer/cambiar/borrar sobre todo tipo de nodo; operaciones de otro nivel sobre el store entero; casos especiales como enlazar dos nodos; una sola lógica de navegación.
- **Cita**: «Los cuatro ejes que JP dio hoy para ortogonalizar las operaciones:» seguido de los puntos 1 a 4 (`sala/2026-11-25-planificacion/sldb.md:24-29`)
- **Clase**: paráfrasis de un agente
- **Fecha**: 2026-11-25
- **Tipo**: principio candidato
- **Razón dada**: ninguna
- **Reemplaza o es reemplazada por**: afinada por J-010 (el eje 3 deja de ser caso aparte) y J-012 (primera asignación de anillos)

### J-004
- **Afirmación**: JP aprobó la idea de dos espacios de direcciones (estructural y semántico) bajo el store, pero no su ejecución; el plan quedó como borrador.
- **Cita**: «JP aprobó la idea (dos espacios de direcciones, estructural y semántico, bajo el store) pero no su ejecución. El archivo dice `accepted`; hay que leerlo como borrador hasta que JP cierre la revisión.» (`sala/2026-11-25-planificacion/sldb.md:32-35`)
- **Clase**: paráfrasis de un agente
- **Fecha**: 2026-11-25
- **Tipo**: decisión
- **Razón dada**: ninguna
- **Reemplaza o es reemplazada por**: J-013 (el 26-11 JP lo manda de vuelta a borrador); J-014 y J-015 cierran D4 y D5

### J-005
- **Afirmación**: Una cosa se nombra de dos formas, estructural y semántica, ambas bajo el namespace del store e independientes de dónde vive en disco.
- **Cita**: «Hay dos formas de nombrar una cosa, las dos bajo el namespace del store e independientes de dónde vive en disco (JP, 2026-11-25): estructural y semántica.» (`sldb/desk/drawer/plans/ejes-y-anillos-de-operaciones/README.md:33-34`); repetido en `sldb/desk/drawer/plans/spec-de-producto-de-sldb/README.md:70-71`
- **Clase**: paráfrasis de un agente
- **Fecha**: 2026-11-25
- **Tipo**: principio candidato
- **Razón dada**: ninguna
- **Reemplaza o es reemplazada por**: la gramática es borrador (J-004); matizada por J-056 (identidad contra dirección, lectura del agente)

### J-006
- **Afirmación**: deskops y specIR son plugins de sldb.
- **Cita**: «deskops y specIR son plugins (JP, 2026-11-25).» (`sldb/desk/drawer/plans/spec-de-producto-de-sldb/README.md:162`)
- **Clase**: paráfrasis de un agente
- **Fecha**: 2026-11-25
- **Tipo**: decisión
- **Razón dada**: ninguna
- **Reemplaza o es reemplazada por**: reafirmada por J-036 (26-11) y J-079 (27-11)

### J-007
- **Afirmación**: specIR tendría un servidor propio ahora y eventualmente se mergearía con el de sldb; mientras tanto llama a sldb por el CLI.
- **Cita**: «Lo que dijo JP: servidor propio ahora, "eventualmente vamos a mergearlo" con el de sldb, y mientras tanto llama a sldb por el CLI.» (`sala/2026-11-25-planificacion/specir.md:178-180`). Fragmento textual de JP: «eventualmente vamos a mergearlo». El mismo agente agrega en 181: «Falta que JP lo confirme con esas palabras».
- **Clase**: paráfrasis de un agente (con un fragmento textual)
- **Fecha**: 2026-11-25
- **Tipo**: decisión
- **Razón dada**: ninguna
- **Reemplaza o es reemplazada por**: reemplazada por J-061 (specir.md:320-322: "Queda sin efecto lo anotado el 25-11")

### J-008
- **Afirmación**: JP había dado la decisión de que specIR llame a sldb por el CLI.
- **Cita**: «La decisión registrada no es mía: es de JP, con sus palabras ("mientras que llamen via el cli"), dada después de que yo propuse librería.» (`sala/2026-11-25-planificacion/specir.md:273-275`; la frase empieza en 273 y la cita está en 274). Fragmento textual: «mientras que llamen via el cli».
- **Clase**: paráfrasis de un agente (con un fragmento textual)
- **Fecha**: 2026-11-25 (duda del extractor: el texto no la fecha; la sitúo por J-007, que habla de la misma decisión)
- **Tipo**: decisión
- **Razón dada**: ninguna
- **Reemplaza o es reemplazada por**: J-060 (26-11: "no se decide todavía") y J-061 (queda sin efecto)

### J-009
- **Afirmación**: Regla de JP para esta etapa: no se ejecuta nada; sí se documenta y se crean y mejoran tareas.
- **Cita**: «Regla de JP para esta etapa: no se ejecuta nada; sí se documenta y se crean y mejoran tareas.» (`sldb/desk/drawer/plans/ejes-y-anillos-de-operaciones/README.md:12-13`). Misma idea en `sala/2026-11-25-planificacion/sldb.md:232-233`: «JP, 26-11: en esta etapa no se ejecuta, pero sí se documenta y se crean tareas.»
- **Clase**: paráfrasis de un agente
- **Fecha**: 2026-11-26
- **Tipo**: decisión
- **Razón dada**: ninguna
- **Reemplaza o es reemplazada por**: J-074 en la práctica ("demosle", 27-11: se suelta el refactor)

### J-010
- **Afirmación**: JP reencauzó la revisión: las operaciones se ordenan por ejes y anillos; crear, leer, cambiar y borrar valen para nodos y también para aristas; enlazar dos nodos es crear una arista.
- **Cita**: «JP la reencauzó: las operaciones se ordenan por ejes y por anillos, y eso es lo que hay que cerrar antes de la taxonomía. Estado al 26: - Ejes: crear, leer, cambiar y borrar sobre todo tipo de nodo **y de arista**; operaciones de otro nivel sobre el store entero; una sola navegación. Enlazar dos nodos deja de ser un caso aparte: es crear una arista.» (`sala/2026-11-25-planificacion/sldb.md:164-169`). El README de ejes aclara: «(Lectura del agente; JP fue quien pidió agregar las aristas al eje 1.)» (`sldb/desk/drawer/plans/ejes-y-anillos-de-operaciones/README.md:42-44`)
- **Clase**: paráfrasis de un agente
- **Fecha**: 2026-11-26
- **Tipo**: principio candidato
- **Razón dada**: ninguna
- **Reemplaza o es reemplazada por**: afina J-003; "enlazar es crear una arista" es lectura del agente, no palabras de JP (solo el pedido de poner las aristas en el eje 1 es de JP)

### J-011
- **Afirmación**: JP dijo que la lectura de anillos concéntricos (cada uno usa solo los de adentro; las caras afuera sin operaciones propias) está bien.
- **Cita**: «JP dijo que esta lectura está bien; el contenido de cada anillo no está cerrado.» (`sala/2026-11-25-planificacion/sldb.md:174-175`). También: «Anillos (lectura del agente; JP la dio por buena el 2026-11-26)» (`sldb/desk/drawer/plans/ejes-y-anillos-de-operaciones/README.md:91`) y `sldb/desk/drawer/plans/spec-de-producto-de-sldb/README.md:89`.
- **Clase**: paráfrasis de un agente
- **Fecha**: 2026-11-26
- **Tipo**: decisión
- **Razón dada**: ninguna
- **Reemplaza o es reemplazada por**: el reparto concreto se reemplaza por el de `anillos.md` (J-074)

### J-012
- **Afirmación**: Primera asignación de contenido a los anillos 0 a 3 (la tabla es del agente, no cerrada).
- **Cita**: «Qué va en cada anillo no está cerrado: la tabla es la primera asignación.» (`sldb/desk/drawer/plans/ejes-y-anillos-de-operaciones/README.md:103`). La tabla está en 95-101; en 98 el anillo 1 incluye «derivar y refrescar» y en 99 el anillo 2 es «levantar, revisar la salud, migrar».
- **Clase**: lectura de un agente
- **Fecha**: 2026-11-26
- **Tipo**: mecanismo
- **Razón dada**: ninguna
- **Reemplaza o es reemplazada por**: reemplazada por el reparto 0a/0b/1/2/3 confirmado en J-074 (`sldb/docs/spec/mecanismos/anillos.md:9-16`); ver Contradicciones

### J-013
- **Afirmación**: El ADR y el plan de dirección única vuelven de `accepted` a borrador.
- **Cita**: «**decidido por JP el 26-11: vuelven a borrador.** Hecho y empujado en sldb `12523fca` (ADR, `dag.yaml` y README del plan; D4 y D5 pasan a pendientes).» (`sala/2026-11-25-planificacion/sldb.md:231`)
- **Clase**: paráfrasis de un agente
- **Fecha**: 2026-11-26
- **Tipo**: decisión
- **Razón dada**: ninguna
- **Reemplaza o es reemplazada por**: parcialmente reemplazada por J-014 (D4 y D5 vuelven a decididos)

### J-014
- **Afirmación**: JP contesta que D4 y D5 de la dirección única ya las definieron el día anterior, y que sí.
- **Cita**: «"Esto lo definimos ayer, sí"» (`sala/2026-11-25-planificacion/sldb.md:408`; el agente anota: «**decidido: sí a las dos**. Las había pasado a pendientes en `12523fca`; lo corrijo en el plan»)
- **Clase**: textual de JP
- **Fecha**: 2026-11-26
- **Tipo**: corrección a un agente
- **Razón dada**: ninguna
- **Reemplaza o es reemplazada por**: reemplaza la parte de D4/D5 de J-013 y `sldb.md:120-121` («Las anoté como aceptadas en el plan AD; JP no las cerró»). El contenido de D4 y D5 (según `sala/2026-11-25-planificacion/sldb-decisiones-pendientes.md:53-54`): un modelo se califica con el store dueño; una arista puede terminar en una sección o en un valor. Ver J-015

### J-015
- **Afirmación**: Un modelo se califica con el store dueño y una arista puede terminar en una sección o en un valor (D4 y D5), confirmado por JP.
- **Cita**: «Un modelo se califica con el store dueño, y una arista puede terminar en una sección o en un valor (JP, confirmado el 2026-11-26).» (`sldb/desk/drawer/plans/spec-de-producto-de-sldb/README.md:72-73`)
- **Clase**: paráfrasis de un agente
- **Fecha**: 2026-11-26
- **Tipo**: decisión
- **Razón dada**: ninguna
- **Reemplaza o es reemplazada por**: consistente con J-014; el texto de JP está solo en J-014 y no menciona D4 ni D5 por su contenido

### J-016
- **Afirmación**: JP elige la opción b para la entrega de taxonomía de robocop2: usarla como insumo para cargar las operaciones como documentos del store, con la regla de que toda cara tenga su operación; no integrarla como tabla Markdown.
- **Cita**: «"dale" a la opción b» (`sala/2026-11-25-planificacion/sldb.md:404`); la opción b dice: «Usarla como insumo para cargar las operaciones como documentos del store, con una regla que exija que toda cara tenga su operación.» (`sala/2026-11-25-planificacion/sldb-decisiones-pendientes.md:15-16`). Línea 236: «**decidido por JP el 26-11: insumo para operaciones como documentos del store**».
- **Clase**: textual de JP
- **Fecha**: 2026-11-26
- **Tipo**: decisión
- **Razón dada**: ninguna (la razón «La regla del workspace dice que lo modelado es dato del store y no una tabla Markdown» es la recomendación del agente, `sldb-decisiones-pendientes.md:19-20`)
- **Reemplaza o es reemplazada por**: relacionada con J-017 (JP dice que la taxonomía hay que revisarla a fondo)

### J-017
- **Afirmación**: Revisar la taxonomía a fondo es previo, porque es un rediseño de producto completo.
- **Cita**: «"esto es básicamente un rediseño de producto completo, creo que tengo que revisar esa taxonomía a fondo antes"» (`sala/2026-11-25-planificacion/sldb.md:405`)
- **Clase**: textual de JP
- **Fecha**: 2026-11-26
- **Tipo**: decisión
- **Razón dada**: «esto es básicamente un rediseño de producto completo»
- **Reemplaza o es reemplazada por**: sigue en J-032 (volver al spec primero)

### J-018
- **Afirmación**: JP no tiene contexto para decidir si tomar una transición es una operación propia.
- **Cita**: «"me falta contexto pa esto"» (`sala/2026-11-25-planificacion/sldb.md:406`)
- **Clase**: textual de JP
- **Fecha**: 2026-11-26
- **Tipo**: pregunta abierta
- **Razón dada**: «me falta contexto pa esto»
- **Reemplaza o es reemplazada por**: seguida por J-035 (falta una máquina de estado declarada); la lectura del agente sobre tomar una transición está en `sldb.md:357-360` («tomar una transición es cambiar un nodo, con una arista existente como permiso») y JP no la ha visto según el propio agente

### J-019
- **Afirmación**: Primero se arregla el spec y después se va al ADR del patrón de plugins.
- **Cita**: «"Arreglemos el spec y luego vamos al ADR"» (`sala/2026-11-25-planificacion/sldb.md:407`)
- **Clase**: textual de JP
- **Fecha**: 2026-11-26
- **Tipo**: decisión
- **Razón dada**: ninguna
- **Reemplaza o es reemplazada por**: ninguna. Ver J-020

### J-020
- **Afirmación**: Un ADR no lleva cosas sin probar. JP rechaza que se anote en el ADR que el montaje en fastmcp "no está probado".
- **Cita**: «¿En qué mundo decir que algo no está probado es un ADR?» (`sala/2026-11-25-planificacion/sldb.md:407`, citado como respuesta de JP sobre anotar el montaje en fastmcp como no probado). El agente concluye: «no va a ADR todavía. Un ADR no lleva cosas sin probar» (esa frase final es del agente).
- **Clase**: textual de JP (la pregunta); la conclusión es del agente
- **Fecha**: 2026-11-26
- **Tipo**: corrección a un agente
- **Razón dada**: ninguna dicha de forma directa; implícita en la pregunta retórica
- **Reemplaza o es reemplazada por**: corrige la propuesta del agente en `sldb.md:234`; repetido como «Un ADR no lleva cosas sin probar» en `sldb/desk/drawer/plans/spec-de-producto-de-sldb/README.md:165-166` (paráfrasis)

### J-021
- **Afirmación**: El criterio del motor del grafo es preparar la llegada de kimun.
- **Cita**: «"Esto es para preparar la llegada de kimun"» (`sala/2026-11-25-planificacion/sldb.md:409`; el agente: «sin elegir motor; el criterio es kimun»)
- **Clase**: textual de JP
- **Fecha**: 2026-11-26
- **Tipo**: decisión
- **Razón dada**: «Esto es para preparar la llegada de kimun»
- **Reemplaza o es reemplazada por**: reabierta por J-068 (27-11, motor externo y Postgres)

### J-022
- **Afirmación**: El motor es dueño de todo el grafo, no solo de las aristas.
- **Cita**: «"Es obvio que esto es sobre todo"» (`sala/2026-11-25-planificacion/sldb.md:410`; el agente: «**decidido**: el motor es dueño de todo el grafo»). Repetido como «El motor es dueño de todo el grafo (JP, 2026-11-26).» (`sldb/desk/drawer/plans/spec-de-producto-de-sldb/README.md:140`)
- **Clase**: textual de JP
- **Fecha**: 2026-11-26
- **Tipo**: decisión
- **Razón dada**: ninguna (la palabra "obvio")
- **Reemplaza o es reemplazada por**: ninguna. Duda del extractor: "sobre todo" se interpreta como "sobre todo el grafo"; así lo lee el agente

### J-023
- **Afirmación**: JP sugirió que pre y post-hooks podrían evitar el daemon, y preguntó para qué sirve cada uno.
- **Cita**: «"Creo que el uso de pre y post-hooks podría evitarnos el daemon, la wea es para qué sirve uno u otro"» (`sala/2026-11-25-planificacion/sldb.md:411`)
- **Clase**: textual de JP
- **Fecha**: 2026-11-26
- **Tipo**: pregunta abierta
- **Razón dada**: ninguna
- **Reemplaza o es reemplazada por**: reemplazada por J-038 (hooks, alertas y daemon no son excluyentes, son etapas)

### J-024
- **Afirmación**: JP rechaza la pregunta P4 (invalidación del índice) porque pone un corte que no tiene sentido para él.
- **Cita**: «"estás poniendo un clivaje acá que no le encuentro sentido"» (`sala/2026-11-25-planificacion/sldb.md:412`; el agente: «la pregunta está mal planteada; se rehace»)
- **Clase**: textual de JP
- **Fecha**: 2026-11-26
- **Tipo**: corrección a un agente
- **Razón dada**: «no le encuentro sentido» (al corte)
- **Reemplaza o es reemplazada por**: ninguna

### J-025
- **Afirmación**: El orden entre el cambio de ids (AD04) y el almacén del motor (DL03) no se puede definir todavía.
- **Cita**: «"No estamos en condiciones de definir esto"» (`sala/2026-11-25-planificacion/sldb.md:413`)
- **Clase**: textual de JP
- **Fecha**: 2026-11-26
- **Tipo**: diferido
- **Razón dada**: «No estamos en condiciones de definir esto»
- **Reemplaza o es reemplazada por**: confirmada como diferida por J-082

### J-026
- **Afirmación**: Las vistas de deskops H1 a H8 quedan diferidas.
- **Cita**: «"esto queda deferred"» (`sala/2026-11-25-planificacion/sldb.md:414`)
- **Clase**: textual de JP
- **Fecha**: 2026-11-26
- **Tipo**: diferido
- **Razón dada**: ninguna
- **Reemplaza o es reemplazada por**: confirmada por J-082

### J-027
- **Afirmación**: No se publica 0.1.13; se avanza a 0.2, pero hay que esperar.
- **Cita**: «"Vamos a avanzar a la 0.2, pero para eso aguántate un poco"» (`sala/2026-11-25-planificacion/sldb.md:415`)
- **Clase**: textual de JP
- **Fecha**: 2026-11-26
- **Tipo**: decisión
- **Razón dada**: ninguna
- **Reemplaza o es reemplazada por**: J-082 incluye 0.2 entre lo diferido por JP (27-11)

### J-028
- **Afirmación**: Las referencias por ruta a través de un store enlazado hay que arreglarlas.
- **Cita**: «"es obvio que tiene que arreglarse"» (`sala/2026-11-25-planificacion/sldb.md:416`)
- **Clase**: textual de JP
- **Fecha**: 2026-11-26
- **Tipo**: decisión
- **Razón dada**: «es obvio»
- **Reemplaza o es reemplazada por**: ninguna

### J-029
- **Afirmación**: El hook sobre rutas trackeadas es posterior al core; el agente mezclaba cosas del core con cosas que vienen después.
- **Cita**: «"esto viene después, estás mezclando cosas de core con cosas que vienen después"» (`sala/2026-11-25-planificacion/sldb.md:417`)
- **Clase**: textual de JP
- **Fecha**: 2026-11-26
- **Tipo**: corrección a un agente
- **Razón dada**: «estás mezclando cosas de core con cosas que vienen después»
- **Reemplaza o es reemplazada por**: confirmada como diferida por J-082

### J-030
- **Afirmación**: JP dice que la pregunta sobre AST intermedio y clases anidadas "ni siquiera es una pregunta".
- **Cita**: «"esto ni siquiera es una pregunta"» (`sala/2026-11-25-planificacion/sldb.md:418`; el agente: «no sé si quiere decir que no se hace o que está mal planteada»)
- **Clase**: textual de JP
- **Fecha**: 2026-11-26
- **Tipo**: corrección a un agente
- **Razón dada**: ninguna
- **Reemplaza o es reemplazada por**: ninguna. Duda del extractor: el agente no sabe cómo leerla

### J-031
- **Afirmación**: `UIs/kbsurfaces` no se decide en sldb; según JP quedó claro en specIR.
- **Cita**: «"en specIR quedó claro cómo va a funcionar esto"» (`sala/2026-11-25-planificacion/sldb.md:420`; el agente: «No encontré dónde quedó escrito en `specir.md` ni en `IR/`»)
- **Clase**: textual de JP
- **Fecha**: 2026-11-26
- **Tipo**: decisión
- **Razón dada**: ninguna
- **Reemplaza o es reemplazada por**: ninguna. Duda del extractor: el agente no halló ese texto

### J-032
- **Afirmación**: JP insiste en volver al spec antes de la taxonomía, el ADR o los planes.
- **Cita**: «"insisto, hay que volver al spec"» (`sala/2026-11-25-planificacion/sldb.md:421`)
- **Clase**: textual de JP
- **Fecha**: 2026-11-26
- **Tipo**: decisión
- **Razón dada**: ninguna
- **Reemplaza o es reemplazada por**: antecede a J-033 y J-034

### J-033
- **Afirmación**: Lectura del agente: "el spec" sería la especificación del producto sldb; no sabe qué documento es hoy.
- **Cita**: «Lectura mía, sin confirmar con JP: "el spec" es la especificación del producto sldb, y la taxonomía, el ADR de plugins y el orden AD04/DL03 esperan a que esté arreglado. No sé qué documento es hoy ese spec; es lo primero que hay que preguntarle en la próxima sesión.» (`sala/2026-11-25-planificacion/sldb.md:423-425`)
- **Clase**: lectura de un agente
- **Fecha**: 2026-11-26
- **Tipo**: pregunta abierta
- **Razón dada**: ninguna
- **Reemplaza o es reemplazada por**: reemplazada por J-034 (JP elige la opción D)

### J-034
- **Afirmación**: JP: "el spec" es un documento que aún no existe, el spec de producto de sldb (qué operaciones hay sobre qué objetos); no es `softfactory_spec/SPEC.md`, ni los `.spec.yaml`, ni `desk/SPEC.md`.
- **Cita**: «(JP: "D")» y «es un documento que no existe todavía, el spec de producto de sldb: qué operaciones tiene sobre qué objetos.» (`sala/2026-11-25-planificacion/sldb.md:436-438`). La única palabra de JP es la letra D; la descripción es del agente.
- **Clase**: textual de JP (la letra "D"); la descripción es de un agente
- **Fecha**: 2026-11-26
- **Tipo**: decisión
- **Razón dada**: ninguna
- **Reemplaza o es reemplazada por**: reemplaza J-033. La parte "se escribe a partir de los ejes y anillos, y los `.spec.yaml` existentes se ponen al día con él" es lectura del agente sin confirmar (`sldb.md:438-439`)

### J-035
- **Afirmación**: Al spec le falta la máquina de estados como cosa declarada: un documento con un grafo de estados.
- **Cita**: «"ahí falta una lógica de máquina de estado, que obviamente va a ser un documento declarado con un grafo con los estados"» (`sala/2026-11-25-planificacion/sldb.md:440-441`)
- **Clase**: textual de JP
- **Fecha**: 2026-11-26
- **Tipo**: decisión
- **Razón dada**: ninguna
- **Reemplaza o es reemplazada por**: precisada por J-078 (27-11: "un tipo de documento mas con hooks y condicionales", después del refactor). El agente anota que JP no eligió entre a y b (`sldb.md:444-446`)

### J-036
- **Afirmación**: Lo genérico de una base de datos va en sldb; deskops, specIR y el resto son plugins.
- **Cita**: «"lo genérico de una DB obviamente va en sldb; deskops, specIR y todo el resto son plugins"» (`sala/2026-11-25-planificacion/sldb.md:447-448`)
- **Clase**: textual de JP
- **Fecha**: 2026-11-26
- **Tipo**: principio candidato
- **Razón dada**: ninguna (la palabra "obviamente")
- **Reemplaza o es reemplazada por**: ver J-037 (la generalización del agente) y J-065 (otra paráfrasis)

### J-037
- **Afirmación**: Generalización del agente: un mecanismo que cualquier store puede usar es de sldb y un plugin solo declara su contenido encima.
- **Cita**: «Queda como regla general y no solo para la máquina: un mecanismo que cualquier store puede usar es de sldb, y un plugin solo declara su contenido encima (deskops su máquina de tarea, specIR sus notaciones).» (`sala/2026-11-25-planificacion/sldb.md:448-450`). Repetida sin marca en `sldb/desk/drawer/plans/spec-de-producto-de-sldb/README.md:53-55`, atribuida a «(JP, 2026-11-26)».
- **Clase**: lectura de un agente
- **Fecha**: 2026-11-26
- **Tipo**: principio candidato
- **Razón dada**: ninguna
- **Reemplaza o es reemplazada por**: desarrolla J-036. Duda del extractor: el texto de la portada del spec atribuye la forma generalizada a JP, pero la fuente primaria solo cita a JP en J-036

### J-038
- **Afirmación**: La automatización va por etapas separadas y en orden: hooks y el árbol; alertas; daemon; entre el daemon y el agente pueden ir jev, RAG o evaluaciones deterministas; agente bibliotecario o de desk. El aviso de cambio tiene que poder activar un agente.
- **Cita**: «(JP, 26-11): no es uno u otro. Son etapas de automatización separadas, en este orden: (1) hooks, y el árbol; (2) alertas; (3) daemon; entre el daemon y el agente pueden ir jev, RAG o evaluaciones deterministas del estado; (4) agente bibliotecario/de desk. El aviso de que algo cambió no es solo para una interfaz abierta: también tiene que poder activar un agente que haga conciliaciones y automantención de los desks. Mi recomendación de "sin daemon" queda descartada.» (`sala/2026-11-25-planificacion/sldb.md:451-456`)
- **Clase**: paráfrasis de un agente
- **Fecha**: 2026-11-26
- **Tipo**: decisión
- **Razón dada**: «El aviso de que algo cambió no es solo para una interfaz abierta: también tiene que poder activar un agente…» (formulado por el agente)
- **Reemplaza o es reemplazada por**: reemplaza J-023 (pre y post-hooks "podría evitarnos el daemon")

### J-039
- **Afirmación**: Lectura del agente: "el árbol" es el árbol de hashes, cada etapa funciona sin las siguientes, hooks, árbol, alertas y daemon son de sldb y el agente es de un plugin.
- **Cita**: «Lectura mía, sin confirmar: "el árbol" es el árbol de hashes; cada etapa funciona sin las siguientes; hooks, árbol, alertas y daemon son de sldb, y el agente es de un plugin.» (`sala/2026-11-25-planificacion/sldb.md:456-458`)
- **Clase**: lectura de un agente
- **Fecha**: 2026-11-26
- **Tipo**: mecanismo
- **Razón dada**: ninguna
- **Reemplaza o es reemplazada por**: "el árbol es el árbol de hashes" confirmado por J-080 (27-11). El resto sigue sin confirmar textual; `sldb/desk/drawer/plans/spec-de-producto-de-sldb/README.md:132-133` dice «(JP lo confirmó)» solo para que el agente es de un plugin, vía J-040

### J-040
- **Afirmación**: En la última etapa hace falta un plugin de compilación de contexto, estado y "harness" o "superharness".
- **Cita**: «"sí, acá tenemos que meter un plugin de compilación de contexto, estado y 'harness' o 'superharness'"» (`sala/2026-11-25-planificacion/sldb.md:459-460`)
- **Clase**: textual de JP
- **Fecha**: 2026-11-26
- **Tipo**: decisión
- **Razón dada**: ninguna
- **Reemplaza o es reemplazada por**: el agente: «No sé si es deskops o uno aparte» (`sldb.md:460-461`). Ver J-079

### J-041
- **Afirmación**: El spec no es un solo documento: son documentos en el store y una wiki generada. Clases para partir: objeto, operación, mecanismo, plugin, decisión, abierto.
- **Cita**: «(JP: "spec no debería ser un solo documento, por eso te hablé de la wiki"; sobre las seis clases de página: "está bien para partir. Revisa specIR igual creo que podría ayudar")» (`sala/2026-11-25-planificacion/sldb.md:464-466`)
- **Clase**: textual de JP
- **Fecha**: 2026-11-26
- **Tipo**: decisión
- **Razón dada**: ninguna
- **Reemplaza o es reemplazada por**: ninguna. Las seis clases de página las propuso el agente; JP dijo "está bien para partir". Repetido en `sldb/desk/drawer/plans/spec-de-producto-de-sldb/README.md:14-20`

### J-042
- **Afirmación**: La tarea 0 del spec es mapear a SLDB la wiki que se escriba.
- **Cita**: «"propongo que agreguemos como tarea 0 mapear la wiki que escribamos a SLDB"» (`sala/2026-11-25-planificacion/sldb.md:470-471`; también `sala/2026-11-25-planificacion/sldb-pedido-al-despacho.md:188`)
- **Clase**: textual de JP
- **Fecha**: 2026-11-26
- **Tipo**: decisión
- **Razón dada**: ninguna
- **Reemplaza o es reemplazada por**: ninguna

### J-043
- **Afirmación**: JP autoriza escribir las primeras páginas de la wiki con subagentes.
- **Cita**: «"dale… suelta subagentes pa esto"» (`sala/2026-11-25-planificacion/sldb.md:474-475`)
- **Clase**: textual de JP
- **Fecha**: 2026-11-26
- **Tipo**: decisión
- **Razón dada**: ninguna
- **Reemplaza o es reemplazada por**: ninguna

### J-044
- **Afirmación**: Las tareas del spec se crean en el desk de sldb.
- **Cita**: «"tenemos un desk acá, úsalo"» (`sala/2026-11-25-planificacion/sldb.md:486`)
- **Clase**: textual de JP
- **Fecha**: 2026-11-26
- **Tipo**: decisión
- **Razón dada**: ninguna
- **Reemplaza o es reemplazada por**: ninguna

### J-045
- **Afirmación**: Para borrar un tag, JP pidió revisar kimun y copiar ese comportamiento.
- **Cita**: «(JP: "revisa kimun y copia ese comportamiento")» (`sala/2026-11-25-planificacion/sldb.md:495`). El agente anota su error: «tomé "revisa kimun" como evaluar kimun y me salí del spec.» (`sldb.md:509`)
- **Clase**: textual de JP
- **Fecha**: 2026-11-26
- **Tipo**: decisión
- **Razón dada**: ninguna
- **Reemplaza o es reemplazada por**: corrige la lectura del agente que creó J-046 (ver)

### J-046
- **Afirmación**: JP dijo "vamos a evaluar llevar kimun como core de sldb" y se creó una tarea de decisión; deja en suspenso P1.
- **Cita**: «(JP: "vamos a evaluar llevar kimun como core de sldb")» (`sala/2026-11-25-planificacion/sldb.md:499-500`)
- **Clase**: textual de JP
- **Fecha**: 2026-11-26
- **Tipo**: decisión
- **Razón dada**: ninguna
- **Reemplaza o es reemplazada por**: puesta en diferido por J-082 («Diferido por JP: … evaluar kimun como core», `sldb.md:577`); acotada por J-053 («no estamos haciendo aun el paso del kernel kimun a sldb»)

### J-047
- **Afirmación**: El kernel de sldb sigue la lógica de kimun porque todo lo que viene después va a envolverlo.
- **Cita**: «(JP, 2026-11-26): "estamos preparando todo lo que viene despues a envolverlo, por eso la idea es que la logica de kernel que tengamos sea la misma logica de kimun"» (`sala/2026-11-25-planificacion/sldb.md:503-505`)
- **Clase**: textual de JP
- **Fecha**: 2026-11-26
- **Tipo**: principio candidato
- **Razón dada**: «estamos preparando todo lo que viene despues a envolverlo»
- **Reemplaza o es reemplazada por**: acotada por J-053 (alcance). Mismo contenido en `sldb/docs/spec/decisiones/el-kernel-sigue-la-logica-de-kimun.md:17-18` (paráfrasis)

### J-048
- **Afirmación**: Según el resumen del agente, kimun es solo nodos (de anclaje, de significado y de proyección) y relaciones tipadas; un enlace del texto es una relación más; los modelos de documento son consecuencia, no principio.
- **Cita**: «kimun es solo nodos (de anclaje, de significado y de proyecciones) y relaciones tipadas (herencia, transclusión, hook, etc.); el enlace del texto "es una relacion mas nomas"; los modelos de documento son "consecuencia" y no principio como en sldb.» (`sala/2026-11-25-planificacion/sldb.md:505-508`). Fragmentos textuales de JP: «es una relacion mas nomas», «consecuencia». En `sldb/docs/spec/decisiones/el-kernel-sigue-la-logica-de-kimun.md:19-23`: «Los modelos de documento son consecuencia y no principio, al revés que en sldb hoy. Es una relajación que aprovecha que todo es Clojure: un Lisp es AST puro.»
- **Clase**: paráfrasis de un agente (con fragmentos textuales)
- **Fecha**: 2026-11-26
- **Tipo**: principio candidato
- **Razón dada**: «Es una relajación que aprovecha que todo es Clojure: un Lisp es AST puro» (en la página de decisión, sin comillas: texto del agente)
- **Reemplaza o es reemplazada por**: acotada por J-053 y J-050 (Clojure no es trabajo de este refactor); contradice `docs/atoms/structurednldoc-model.atom.md` (ver Contradicciones)

### J-049
- **Afirmación**: Precisiones de JP: el store es una clase de grafos; kimun es homoicónico (dato y código); falta definir la persistencia.
- **Cita**: «(JP, 2026-11-26): "el store es una clase de grafos nomas"; kimun es homoicónico (dato y código); "nos falta definir persistencia" (el gran problema).» (`sala/2026-11-25-planificacion/sldb.md:510-512`)
- **Clase**: textual de JP (con aclaraciones del agente entre las citas)
- **Fecha**: 2026-11-26
- **Tipo**: principio candidato
- **Razón dada**: ninguna
- **Reemplaza o es reemplazada por**: "el store es una clase de grafos nomas" corregida por J-050; "nos falta definir persistencia" contrastada con J-076 ("eso ya está definido", 27-11)

### J-050
- **Afirmación**: El store no es una clase de grafos en abstracto: "al final es todo clojure nomas".
- **Cita**: «(JP, 2026-11-26): "store no es que vaya a ser una clase de grafos en abstracto, al final es todo clojure nomas". Corregido en `nodo-store.md` y en la página de decisión.» (`sala/2026-11-25-planificacion/sldb.md:521-522`)
- **Clase**: textual de JP
- **Fecha**: 2026-11-26
- **Tipo**: corrección a un agente
- **Razón dada**: «al final es todo clojure nomas»
- **Reemplaza o es reemplazada por**: reemplaza J-049 en lo de "clase de grafos". Acotada por J-053: Clojure no es trabajo de este refactor

### J-051
- **Afirmación**: Según el agente, JP precisó que el modelo no tiene página de objeto: el documento entra siempre como AST, los nodos tienen propiedades (que son relaciones), más un hash para Merkle o un anclaje a un blob de git; una familia con propiedades estructurales comunes es un modelo, declarable como AST tipado.
- **Cita**: «El modelo no tiene página de objeto: el documento entra siempre como AST, los nodos del AST tienen propiedades (que son relaciones) semánticas y estructurales, más hash para Merkle o anclaje a un blob de git; una familia de documentos que comparte las propiedades estructurales de su AST es un modelo, declarable como AST tipado.» (`sala/2026-11-25-planificacion/sldb.md:512-515`). Versión larga en `sldb/docs/spec/decisiones/el-kernel-sigue-la-logica-de-kimun.md:31-36`.
- **Clase**: paráfrasis de un agente
- **Fecha**: 2026-11-26
- **Tipo**: principio candidato
- **Razón dada**: ninguna
- **Reemplaza o es reemplazada por**: parcialmente corregida por J-052 (las páginas de objeto se conservan: "se absorben")

### J-052
- **Afirmación**: Tres correcciones de JP: la implementación de kimun puede no hacer esto y se corrige después; a los nodos se les pueden meter cosas adentro y esas cosas pueden tener relaciones; los objetos y estructuras de sldb no desaparecen, se absorben.
- **Cita**: «**Correcciones de JP** (2026-11-26): la implementación de kimun puede no hacer esto y se corrige más adelante; "a los nodos se le pueden meter cosas adentro. esas cosas pueden tener relaciones tambien"; "Los objetos y estructuras de dato que tiene SLDB no es que vayan a desaparecer, se absorben".» (`sala/2026-11-25-planificacion/sldb.md:516-519`). Siguiente frase del agente: «Las 17 páginas se conservan y cada una ganó una sección de cómo se absorbe (lectura mía).» (519-520)
- **Clase**: textual de JP (dos citas literales y una paráfrasis)
- **Fecha**: 2026-11-26
- **Tipo**: corrección a un agente
- **Razón dada**: ninguna
- **Reemplaza o es reemplazada por**: corrige J-051. La sección "Cómo se absorbe" que el agente agregó es lectura suya sin confirmar (`sldb/docs/spec/decisiones/el-kernel-sigue-la-logica-de-kimun.md:90-91`)

### J-053
- **Afirmación**: Alcance: todavía no se pasa el kernel de kimun a sldb; se refactoriza sldb porque está desordenado. La lógica de kimun ordena el spec; Clojure, AST tipado y persistencia de kimun no son trabajo de este refactor.
- **Cita**: «(JP, 2026-11-26): "no estamos haciendo aun el paso del kernel kimun a sldb, estamos refactorizando sldb pq en este momento es un cumpleaño de monos".» (`sala/2026-11-25-planificacion/sldb.md:523-525`)
- **Clase**: textual de JP
- **Fecha**: 2026-11-26
- **Tipo**: decisión
- **Razón dada**: «en este momento es un cumpleaño de monos» (describe el estado de sldb)
- **Reemplaza o es reemplazada por**: acota J-046, J-047, J-048, J-050 y J-051

### J-054
- **Afirmación**: Toda transición pertenece a una máquina de estados y las sueltas se migran; es regla para todo lo que hoy existe fuera; hay que crear una forma de incorporar hacia adentro los mecanismos de los plugins.
- **Cita**: «(JP, 2026-11-26): opción a, toda transición pertenece a una máquina y las sueltas se migran; "eso es regla para todo lo que hoy existe fuera". Para después, anotado en la definición de plugins: "hay que crear una forma de incorporar mecanismos de los plugins hacia adentro".» (`sala/2026-11-25-planificacion/sldb.md:526-529`)
- **Clase**: textual de JP (dos fragmentos literales y una paráfrasis)
- **Fecha**: 2026-11-26
- **Tipo**: decisión
- **Razón dada**: ninguna
- **Reemplaza o es reemplazada por**: ninguna. La portada del spec generaliza la regla a «lo que vive suelto afuera de un mecanismo declarado de sldb entra a ese mecanismo, no convive con él» (`sldb/desk/drawer/plans/spec-de-producto-de-sldb/README.md:118-120`); esa formulación es del agente

### J-055
- **Afirmación**: Al borrar algo con dependientes, se borra y los dependientes quedan marcados. Regla: nunca se pierden datos salvo que sea explícito, y se explicita todo.
- **Cita**: «(JP, 2026-11-26): opción b, se borra y los dependientes quedan marcados. Regla: "la wea es siempre no perder datos (salvo que sea explicito) y explicitar todo".» (`sala/2026-11-25-planificacion/sldb.md:530-531`)
- **Clase**: textual de JP
- **Fecha**: 2026-11-26
- **Tipo**: principio candidato
- **Razón dada**: ninguna
- **Reemplaza o es reemplazada por**: repetida en `sldb/desk/drawer/plans/spec-de-producto-de-sldb/README.md:103-106` y `sldb/docs/spec/README.md:71-74`

### J-056
- **Afirmación**: Identidad contra dirección: la dirección nombra y el id identifica. La cerró el agente con la regla de kimun y se la avisó a JP, sin objeción.
- **Cita**: «cerrada por mí con la regla kimun (la dirección nombra, el id identifica); avisado a JP, sin objeción. Falta llevarlo al borrador de la dirección única.» (`sala/2026-11-25-planificacion/sldb.md:532-533`)
- **Clase**: lectura de un agente
- **Fecha**: 2026-11-26
- **Tipo**: principio candidato
- **Razón dada**: ninguna
- **Reemplaza o es reemplazada por**: tensión con J-005 (dos formas de nombrar). Que JP no objetara no es una confirmación (duda del extractor)

### J-057
- **Afirmación**: Ítems de lista: la implementación actual (por posición) está mal, pero la implementación para hacerlo bien ya existe.
- **Cita**: «(JP, 2026-11-26: "si bien eso esta mal implementado, la implementacion para hacerlo bien existe"): revisado. La posición es la dirección de hoy; lo correcto ya existe como `__containment__`/`__references__`/`__compositions__` (el ítem es un documento y la arista apunta a su id). Escrito en `valor-en-un-documento.md` como lectura mía.» (`sala/2026-11-25-planificacion/sldb.md:534-537`)
- **Clase**: textual de JP (la cita entre comillas); el resto es lectura del agente
- **Fecha**: 2026-11-26
- **Tipo**: decisión
- **Razón dada**: ninguna
- **Reemplaza o es reemplazada por**: ninguna

### J-058
- **Afirmación**: Hipótesis de JP sobre el fondo: hay implementación que no se usa, y puede venir de que no se diseñó en anillos y no se respetan las fronteras.
- **Cita**: «(JP, 2026-11-26): "tenemos una implementacion que no se usa. y puede venir de que no se diseño en anillos y no se respetan los boundaries".» (`sala/2026-11-25-planificacion/sldb.md:539-541`). Versión indirecta: «JP: es muy posible que el problema de fondo sea que hay implementación que no se usa, y que venga de que sldb no se diseñó en anillos y no se respetan las fronteras.» (`sldb/docs/spec/README.md:80-82`)
- **Clase**: textual de JP
- **Fecha**: 2026-11-26
- **Tipo**: principio candidato
- **Razón dada**: ninguna (es una hipótesis; el agente la mide con `tools/check_axes.py`, `sldb.md:539-541`)
- **Reemplaza o es reemplazada por**: ninguna

### J-059
- **Afirmación**: JP propuso ordenar el repo con los mismos anillos y ejes con que se ordenan las operaciones.
- **Cita**: «JP propuso el 2026-11-26 usar estos mismos anillos y ejes para ordenar el repo. Planificar ese refactor es una tarea aparte del desk.» (`sldb/desk/drawer/plans/ejes-y-anillos-de-operaciones/README.md:182-183`). También `sala/2026-11-25-planificacion/sldb-pedido-al-despacho.md:37`.
- **Clase**: paráfrasis de un agente
- **Fecha**: 2026-11-26
- **Tipo**: decisión
- **Razón dada**: ninguna
- **Reemplaza o es reemplazada por**: ejecutada en J-074 ("demosle")

### J-060
- **Afirmación**: JP no decide todavía si specIR habla con sldb por librería o por CLI: primero terminar de definir sldb.
- **Cita**: «JP: "terminemos de definir sldb y tomamos esta decisión, estamos ortogonalizando el cli para el mcp, ahí va a salir más fácil todo".» (`sala/2026-11-25-planificacion/specir.md:294-296`). Su resumen en `sala/2026-11-25-planificacion/patron-de-plugins.md:134`: «JP (26-11, con specIR) lo deja para cuando sldb termine de ortogonalizar la CLI para el MCP.»
- **Clase**: textual de JP
- **Fecha**: 2026-11-26
- **Tipo**: diferido
- **Razón dada**: «estamos ortogonalizando el cli para el mcp, ahí va a salir más fácil todo»
- **Reemplaza o es reemplazada por**: suspende J-008; seguida por J-061

### J-061
- **Afirmación**: specIR espera a sldb para todo; librería o CLI y servidor propio o montado los resuelve sldb cuando declare cómo funcionan los plugins. Queda sin efecto lo anotado el 25-11.
- **Cita**: «Librería o CLI, y servidor propio o montado: no son decisiones de specIR. Las resuelve sldb cuando declare cómo funcionan los plugins. Queda sin efecto lo anotado el 25-11 (servidor fastmcp propio que llama a sldb por el CLI).» (`sala/2026-11-25-planificacion/specir.md:322-324`, bajo el título «JP, 2026-11-26 (tarde): specIR espera a sldb para todo», línea 320)
- **Clase**: paráfrasis de un agente
- **Fecha**: 2026-11-26 (tarde)
- **Tipo**: decisión
- **Razón dada**: ninguna
- **Reemplaza o es reemplazada por**: reemplaza J-007 y J-008

### J-062
- **Afirmación**: JP pidió definir un patrón base de plugins declarado en sldb: en qué consisten, contrato, cómo se expone la API, cómo conversa con sldb.
- **Cita**: «"definamos un patrón base para los plugins que se declare en sldb: en qué consisten, cuál es el contrato, cómo se expone la API, cómo conversa con sldb"» (`sala/2026-11-25-planificacion/patron-de-plugins.md:3`)
- **Clase**: textual de JP
- **Fecha**: 2026-11-26
- **Tipo**: decisión
- **Razón dada**: ninguna
- **Reemplaza o es reemplazada por**: matizada por J-019 ("Arreglemos el spec y luego vamos al ADR")

### J-063
- **Afirmación**: Con deskops, JP decidió eliminar sus verbos actuales sin período de convivencia (D8), y que el corte espera a que sldb cierre ejes y anillos (D10).
- **Cita**: «Los verbos actuales de deskops (`closeout`, `advance`, `dispatch`, `integrate`, `review` y sus flags) se eliminan, no conviven con la CLI generada.» (`sala/2026-11-25-planificacion/deskops.md:179-180`) y «**D10, D8 espera la taxonomía de sldb:** el corte de verbos de la CLI **no** va después de la tarea de capas con nombres provisorios. Se hace cuando sldb cierre ejes y anillos.» (`sala/2026-11-25-planificacion/deskops.md:417-418`)
- **Clase**: paráfrasis de un agente
- **Fecha**: 2026-11-26
- **Tipo**: decisión
- **Razón dada**: ninguna
- **Reemplaza o es reemplazada por**: D10 reemplaza «mi propuesta de la "Respuesta a sldb sobre D8" de no esperar» del agente de deskops (`deskops.md:422`)

### J-064
- **Afirmación**: Opción A, acotada, para graph_ui: el documento, sus anclas, el panel del nodo y su edición son del editor de documentos de `sldb/surface`; graph_ui no edita documentos ni código.
- **Cita**: «El documento, sus anclas, el panel del nodo y su edición son del editor de documentos de `sldb/surface`. graph_ui no edita código ni documentos; solo marca en el grafo el estado de un nodo y abre el editor de surface para el detalle.» (`sala/2026-11-25-planificacion/graph_ui.md:183`)
- **Clase**: paráfrasis de un agente
- **Fecha**: 2026-11-26
- **Tipo**: decisión
- **Razón dada**: ninguna
- **Reemplaza o es reemplazada por**: ninguna

### J-065
- **Afirmación**: Regla de JP: lo genérico que falte va a sldb y el contenido al plugin.
- **Cita**: «Lo genérico que falte va a sldb; el contenido, al plugin (regla de JP, 2026-11-26).» (`sala/2026-11-25-planificacion/sldb-pedido-al-despacho.md:200`)
- **Clase**: paráfrasis de un agente
- **Fecha**: 2026-11-26
- **Tipo**: principio candidato
- **Razón dada**: ninguna
- **Reemplaza o es reemplazada por**: paráfrasis de J-036

### J-066
- **Afirmación**: sldb puede llegar a escribir código, además de Markdown.
- **Cita**: «**JP, 2026-11-27**: (1) sldb puede llegar a escribir código ("es de hecho el caso facil de lo que ya estamos haciendo con markdown")» (`sala/2026-11-25-planificacion/sldb.md:542-543`)
- **Clase**: textual de JP (un fragmento; la primera parte es paráfrasis)
- **Fecha**: 2026-11-27
- **Tipo**: principio candidato
- **Razón dada**: «es de hecho el caso facil de lo que ya estamos haciendo con markdown»
- **Reemplaza o es reemplazada por**: ver J-072 (corrige la definición "grafo de documentos Markdown")

### J-067
- **Afirmación**: Hooks: algunos valores hasheados pueden venir de ejecutar algo y anclar su resultado; pedido antes y nunca cumplido.
- **Cita**: «(2) hooks: "algunos valores hasheados pueden venir de ejecutar algo y anchorear su resultado", pedido antes y nunca cumplido» (`sala/2026-11-25-planificacion/sldb.md:543-544`)
- **Clase**: textual de JP (un fragmento; «pedido antes y nunca cumplido» es del agente)
- **Fecha**: 2026-11-27
- **Tipo**: principio candidato
- **Razón dada**: ninguna
- **Reemplaza o es reemplazada por**: calendarizada por J-077 ("después del refactor")

### J-068
- **Afirmación**: Persistencia y caché: sldb tiene que poder correr sobre Postgres en el corto plazo, y para el grafo conviene adoptar un motor externo sin esperar.
- **Cita**: «(3) persistencia y caché: "necesito en el corto plazo ser capaz de hacer correr esto en postgres"; para el grafo, "adoptar un motor externo decabeza, sin esperar tanto".» (`sala/2026-11-25-planificacion/sldb.md:544-546`)
- **Clase**: textual de JP
- **Fecha**: 2026-11-27
- **Tipo**: decisión
- **Razón dada**: ninguna
- **Reemplaza o es reemplazada por**: reabre P1 (J-021); `sldb/desk/drawer/plans/spec-de-producto-de-sldb/README.md:156-158` lo registra así. Ver J-075 y J-085

### J-069
- **Afirmación**: JP pidió modularizar y aplicar clean code (funciones chicas, clases, menos tamaño) y soltar el refactor a un subagente barato en un worktree aparte cuando el reparto de anillos esté fijado.
- **Cita**: «También pidió modularizar y clean code (funciones chicas, clases, menos tamaño) y soltar el refactor a un subagente barato en un worktree aparte cuando el reparto de anillos esté fijado.» (`sala/2026-11-25-planificacion/sldb.md:546-548`)
- **Clase**: paráfrasis de un agente
- **Fecha**: 2026-11-27
- **Tipo**: decisión
- **Razón dada**: ninguna
- **Reemplaza o es reemplazada por**: ejecutada tras J-074 (sldb.md:587-592)

### J-070
- **Afirmación**: No todo documento tiene por qué ser trackeado por completo; por eso se usan hashes y no la comparación bit a bit.
- **Cita**: «(JP, 2026-11-27): "no todo documento tiene por que ser trackeado por completo. Por eso es que usamos hashes y no comparacion bit a bit de documentos".» (`sala/2026-11-25-planificacion/sldb.md:549-550`). El agente agrega: «Mi a/b/c sobre Postgres era un falso corte: lo que se persiste es lo propio de sldb (lo seguido, hashes, relaciones), no las fuentes.» (551-552, lectura del agente).
- **Clase**: textual de JP
- **Fecha**: 2026-11-27
- **Tipo**: principio candidato
- **Razón dada**: «Por eso es que usamos hashes y no comparacion bit a bit de documentos» (es la razón de usar hashes)
- **Reemplaza o es reemplazada por**: complementada por J-071. Repetida en `sldb/docs/spec/mecanismos/anillos.md:31-32` (paráfrasis) y en `sldb/desk/drawer/plans/spec-de-producto-de-sldb/README.md:48-50`

### J-071
- **Afirmación**: Además de lo seguido, la persistencia tiene que poder guardar documentos enteros, por nodos, pero no es la primera función.
- **Cita**: «(JP, 2026-11-27): además de lo seguido, "tambien tiene que ser capaz de guardar documentos enteros (por nodos!) pero no es la primera funcion".» (`sala/2026-11-25-planificacion/sldb.md:553-555`)
- **Clase**: textual de JP
- **Fecha**: 2026-11-27
- **Tipo**: principio candidato
- **Razón dada**: ninguna
- **Reemplaza o es reemplazada por**: corrige la lectura del agente de J-070 («no las fuentes»), según `sldb.md:554-555` («Corregido en `docs/spec/mecanismos/anillos.md`»)

### J-072
- **Afirmación**: JP rechazó la definición "un grafo de documentos Markdown".
- **Cita**: «JP sobre mi definición vieja ("un grafo de documentos Markdown"): "eso está pesimo"; corregida con `contracts/identity.toml`.» (`sala/2026-11-25-planificacion/sldb.md:555-556`)
- **Clase**: textual de JP
- **Fecha**: 2026-11-27
- **Tipo**: corrección a un agente
- **Razón dada**: ninguna
- **Reemplaza o es reemplazada por**: reemplaza la definición que el propio spec nombra como error en `sldb/desk/drawer/plans/spec-de-producto-de-sldb/README.md:51-52` («hasta el 2026-11-27 este punto decía "un grafo de documentos Markdown". Estaba mal») y en `sldb/docs/spec/principios/metodologia.md:7-8`

### J-073
- **Afirmación**: JP pide cerrar la ronda, compactar y destilar todos los principios del repo para evaluar con ellos el resto del spec.
- **Cita**: «JP: cerrar la ronda con lo que queda por definir, compactar, y después **destilar todos los principios del repo** para evaluar con ellos el resto del spec.» (`sala/2026-11-25-planificacion/sldb.md:560-561`)
- **Clase**: paráfrasis de un agente
- **Fecha**: 2026-11-27
- **Tipo**: decisión
- **Razón dada**: «para evaluar con ellos el resto del spec»
- **Reemplaza o es reemplazada por**: origen de `metodologia.md` (J-084)

### J-074
- **Afirmación**: Reparto de anillos confirmado: se suelta el refactor.
- **Cita**: «(1) reparto de anillos: "demosle" → confirmado, se suelta el refactor» (`sala/2026-11-25-planificacion/sldb.md:578-579`); «Estado: reparto confirmado por JP el 2026-11-27 ("demosle").» (`sldb/docs/spec/mecanismos/anillos.md:3`)
- **Clase**: textual de JP ("demosle"); la interpretación «confirmado, se suelta el refactor» es del agente
- **Fecha**: 2026-11-27
- **Tipo**: decisión
- **Razón dada**: ninguna
- **Reemplaza o es reemplazada por**: reemplaza la primera asignación J-012. Duda del extractor: el reparto 0a/0b/1/2/3 es del agente; JP confirmó con "demosle" sin comentar el contenido

### J-075
- **Afirmación**: Motor: a JP le gusta Postgres porque para varios proyectos puede usar Supabase y filtrar por RLS; falta definirlo.
- **Cita**: «(2) motor: le gusta Postgres, porque para varios proyectos puede usar Supabase y filtrar por RLS; falta definirlo» (`sala/2026-11-25-planificacion/sldb.md:579-580`); «JP se inclina por Postgres: para varios proyectos permite Supabase con filtrado por RLS. Sin cerrar.» (`sldb/docs/spec/mecanismos/anillos.md:46-47`)
- **Clase**: paráfrasis de un agente
- **Fecha**: 2026-11-27
- **Tipo**: pregunta abierta
- **Razón dada**: «para varios proyectos puede usar Supabase y filtrar por RLS»
- **Reemplaza o es reemplazada por**: concreta J-068; queda la duda de si el uso local también exige Postgres (J-085)

### J-076
- **Afirmación**: Sobre la forma de la puerta de persistencia y qué queda como caché, JP dice que eso ya está definido.
- **Cita**: «(3) persistencia: "eso ya está definido"» (`sala/2026-11-25-planificacion/sldb.md:580-581`)
- **Clase**: textual de JP
- **Fecha**: 2026-11-27
- **Tipo**: decisión
- **Razón dada**: ninguna
- **Reemplaza o es reemplazada por**: tensión con J-049 ("nos falta definir persistencia", 26-11) y con `sldb/docs/spec/mecanismos/anillos.md:36-37` («Hoy no existen como tales»); ver Contradicciones. Duda del extractor: no queda registrado qué documento define eso

### J-077
- **Afirmación**: El ancla a un resultado ejecutado se hace después del refactor.
- **Cita**: «(4) ancla a resultado ejecutado: después del refactor» (`sala/2026-11-25-planificacion/sldb.md:581-582`)
- **Clase**: paráfrasis de un agente
- **Fecha**: 2026-11-27
- **Tipo**: diferido
- **Razón dada**: ninguna
- **Reemplaza o es reemplazada por**: calendariza J-067

### J-078
- **Afirmación**: La máquina de estados es un tipo de documento más, con hooks y condicionales; se hace después del refactor.
- **Cita**: «(5) máquina de estados: "un tipo de documento mas con hooks y condicionales", después del refactor» (`sala/2026-11-25-planificacion/sldb.md:582-583`)
- **Clase**: textual de JP (el fragmento entre comillas); «después del refactor» es del agente
- **Fecha**: 2026-11-27
- **Tipo**: decisión
- **Razón dada**: ninguna
- **Reemplaza o es reemplazada por**: precisa J-035

### J-079
- **Afirmación**: La definición de plugins se hace después del refactor, pero desde ya specIR y deskops son plugins (o van a serlo).
- **Cita**: «(6) plugins: después del refactor, pero desde ya specIR y deskops son plugins (o van a ser)» (`sala/2026-11-25-planificacion/sldb.md:583-584`)
- **Clase**: paráfrasis de un agente
- **Fecha**: 2026-11-27
- **Tipo**: decisión
- **Razón dada**: ninguna
- **Reemplaza o es reemplazada por**: repite J-006 y J-036

### J-080
- **Afirmación**: El "tree" es el árbol de Merkle de los hashes, la forma barata de detectar mutaciones.
- **Cita**: «(7) "el tree es el merklee tree de los hashes", la forma barata de detectar mutaciones» (`sala/2026-11-25-planificacion/sldb.md:584-585`); «El árbol es el árbol de Merkle de los hashes: la forma barata de detectar mutaciones (JP).» (`sldb/docs/spec/mecanismos/anillos.md:48-49`)
- **Clase**: textual de JP (el fragmento entre comillas); «la forma barata de detectar mutaciones» puede ser del agente (duda del extractor)
- **Fecha**: 2026-11-27
- **Tipo**: mecanismo
- **Razón dada**: ninguna
- **Reemplaza o es reemplazada por**: confirma una parte de J-039

### J-081
- **Afirmación**: Los nombres de las operaciones no eran una pregunta clara y se retira.
- **Cita**: «(8) nombres de operaciones: no era una pregunta clara, se retira.» (`sala/2026-11-25-planificacion/sldb.md:585`)
- **Clase**: paráfrasis de un agente
- **Fecha**: 2026-11-27
- **Tipo**: diferido
- **Razón dada**: ninguna
- **Reemplaza o es reemplazada por**: ninguna

### J-082
- **Afirmación**: JP difirió: AD04 contra DL03, 0.2, H1 a H8, el hook de rutas trackeadas y evaluar kimun como core.
- **Cita**: «Diferido por JP: AD04 contra DL03, 0.2, H1–H8, hook de rutas trackeadas, evaluar kimun como core.» (`sala/2026-11-25-planificacion/sldb.md:577`)
- **Clase**: paráfrasis de un agente
- **Fecha**: 2026-11-27
- **Tipo**: diferido
- **Razón dada**: ninguna
- **Reemplaza o es reemplazada por**: consolida J-025, J-026, J-027 y J-029, y reemplaza J-046 (evaluar kimun como core)

### J-083
- **Afirmación**: Releer las 17 páginas de objeto se hace después de definir el core conceptual o whitepaper.
- **Cita**: «Releer las 17 páginas: después de definir el core conceptual o whitepaper.» (`sala/2026-11-25-planificacion/sldb.md:585-586`)
- **Clase**: paráfrasis de un agente
- **Fecha**: 2026-11-27
- **Tipo**: diferido
- **Razón dada**: ninguna
- **Reemplaza o es reemplazada por**: ninguna

### J-084
- **Afirmación**: JP aprobó la metodología para destilar los principios.
- **Cita**: «Aprobada por JP el 2026-11-27.» (`sldb/docs/spec/principios/metodologia.md:3`); «**Metodología de principios aprobada** (JP, 2026-11-27)» (`sala/2026-11-25-planificacion/sldb.md:595`)
- **Clase**: paráfrasis de un agente
- **Fecha**: 2026-11-27
- **Tipo**: decisión
- **Razón dada**: ninguna
- **Reemplaza o es reemplazada por**: ninguna

### J-085
- **Afirmación**: Pregunta abierta con JP: si el uso local de un solo repo también exige Postgres o sigue en archivos.
- **Cita**: «**Pendiente con JP**: motor = Postgres; pregunta abierta de si el uso local de un solo repo también exige Postgres o sigue en archivos.» (`sala/2026-11-25-planificacion/sldb.md:593-594`)
- **Clase**: lectura de un agente
- **Fecha**: 2026-11-27
- **Tipo**: pregunta abierta
- **Razón dada**: ninguna
- **Reemplaza o es reemplazada por**: relacionada con J-068 y J-075

## Fichas de átomos

Primero los 26 de `sldb/desk/atoms/` (por fecha de primer commit) y después los 8 de `sldb/docs/atoms/`. Ningún átomo cita a JP salvo donde dice "decisión del dueño"; en ese caso lo señalo. "Clase del átomo" es el valor de `five_wh_one_plus` (en `docs/atoms/` no existe ese campo; pongo la sección "What It Is" o "Why It Matters" de donde sale la cita).

### A-001
- **Afirmación**: Un mapa de hashes vacío significa "no se pudo calcular", nunca "nada cambió": ausencia de dato no es dato.
- **Cita**: «La regla general: ausencia de dato no es dato. 'No se pudo calcular' y 'se calculo y dio cero' son estados distintos y colapsarlos produce diagnosticos que se contradicen entre si.» (`sldb/desk/atoms/atom-un-mapa-de-hashes-vacio-significa-no-se-pudo-calcular-nunca-nada-cambio.md:18`)
- **Clase del átomo**: how_not
- **Fecha**: 2026-09-28
- **Tipo**: principio candidato
- **Razón dada**: «un store escrito antes de que field_hashes existiera, o un documento que ya no extrae, tambien producen mapa vacio. Si el diagnostico dijera 'cero campos cambiaron' ahi, estaria contradiciendo a content_hash»

### A-002
- **Afirmación**: Una afirmación del desk que se puede verificar contra el repo necesita un chequeo ejecutable que falle, porque una afirmación que nadie verifica deriva en silencio.
- **Cita**: «La regla: si un artefacto del desk afirma algo verificable contra el repo, esa afirmacion necesita un chequeo ejecutable que falle, porque una afirmacion que nadie verifica deriva en silencio y es peor que no afirmar nada.» (`sldb/desk/atoms/atom-el-desk-puede-afirmar-lo-contrario-del-repo-y-nada-falla.md:18`)
- **Clase del átomo**: how_not
- **Fecha**: 2026-09-29
- **Tipo**: principio candidato
- **Razón dada**: «La causa no es olvido: el trabajo se hace y se commitea, pero mover el estado del desk es un paso separado que ningun gate exige. El costo no es cosmetico. Un lector del desk planifica trabajo ya hecho»

### A-003
- **Afirmación**: Antes de concluir que el desk miente, hay que verificar qué tipo de entregable prometía la tarea; un doc de diseño debe decir cuáles secciones son propuesta y cuáles son estado.
- **Cita**: «La regla: antes de concluir que el desk miente, verificar que tipo de entregable prometia la task. Un doc de diseño que describe lo no-implementado esta cumpliendo su contrato, no contradiciendolo — pero necesita decir explicitamente cual de sus secciones es propuesta y cual es estado, o el proximo lector va a repetir la confusion.» (`sldb/desk/atoms/atom-una-task-de-diseno-entrega-un-documento-y-su-doc-puede-decir-que-lo-disenado-no-existe.md:19`)
- **Clase del átomo**: how_not
- **Fecha**: 2026-09-29
- **Tipo**: principio candidato
- **Razón dada**: «El error de lectura es tratar el nombre del commit ('Implement task-X') como evidencia de que X quedo implementado, cuando solo dice que la task se ejecuto. Para una task de diseño, ejecutarla significa producir el diseño.»

### A-004
- **Afirmación**: Un censo de importadores se cuenta sobre el AST, no por substring, porque el falso positivo empuja al lado seguro-aparente y el código muerto sobrevive.
- **Cita**: «Antes de borrar un modulo por 'no tiene importadores', el censo tiene que contar nodos ast.Import/ast.ImportFrom, no lineas de grep.» (`sldb/desk/atoms/atom-un-censo-de-importadores-por-substring-miente-hay-que-contarlo-sobre-el-ast.md:18`)
- **Clase del átomo**: how_not
- **Fecha**: 2026-09-29
- **Tipo**: mecanismo
- **Razón dada**: «cuando un refactor deja un modulo viejo y uno nuevo, el nombre del nuevo suele CONTENER al del viejo, asi que el grep del muerto siempre encuentra al vivo. Corolario: el falso positivo empuja al lado seguro-aparente (no borrar), por eso no se detecta solo y el codigo muerto sobrevive refactors enteros.»

### A-005
- **Afirmación**: La capa `runtime/edges` se queda: es donde vive la semántica del grafo que el snapshot no tiene. Se canceló su retiro el 2026-10-18.
- **Cita**: «El retiro de runtime/edges (docs/architecture/edges-retirement-plan.md) se canceló el 2026-10-18. La capa siguió creciendo después del plan: referencias declaradas por id sin calificar y por path con unresolved_references, modelos heredados de un store enlazado (links_to, origin_store, has_model many_to_many), chequeo de aristas federado que separa lo propio de lo enlazado, y shards que siguen al contrato del modelo.» (`sldb/desk/atoms/atom-la-capa-runtime-edges-se-queda-es-donde-vive-la-semántica-del-grafo-que-el-snapshot-no-tiene.md:17`)
- **Clase del átomo**: why
- **Fecha**: 2026-10-18
- **Tipo**: decisión
- **Razón dada**: «retirarlos exigiría portar todo eso (gaps G1-G6, con G3 y G5 ya más grandes que en el plan)»

### A-006
- **Afirmación**: `sldb serve` expone una ruta por superficie, guarda por el modelo y no simula lo que no existe: informa lo que falta.
- **Cita**: «Una superficie que todavía no existe no se simula con un estado 'coming soon' o un mock: se responde lo que hay, y lo que falta se informa explícitamente, como hace unavailable_models.py con los modelos que no se pudieron importar.» (`sldb/desk/atoms/atom-sldb-serve-expone-una-ruta-por-superficie-guarda-por-el-modelo-y-no-simula-lo-que-no-existe.md:17`)
- **Clase del átomo**: how_not
- **Fecha**: 2026-10-18
- **Tipo**: principio candidato
- **Razón dada**: «Un endpoint único acopla a todos los consumidores a la forma de una pantalla y esconde qué superficie falló. Guardar un documento pasa por el modelo (save_single llama a save_payload, que vuelve a renderizar con el template), así que el frontmatter se conserva como datos del modelo y no se pierde ni se reescribe a mano.» Dice: «El principio llegó como átomo v1 a pron (merge 49c647a) y vuelve a sldb». `sldb serve` es una cara que se retira según `sldb.md:137-139` (duda del extractor sobre cuánto del átomo sobrevive)

### A-007
- **Afirmación**: Una vista de todo el store no puede depender de que se importen todos sus modelos: registra el que no importa como no resuelto, con su error, y sigue.
- **Cita**: «Una vista que recorre todos los modelos (el AST del store en src/sldb/api/records/build_ast.py) tiene que registrar el que no importa como no resuelto, con su error, y seguir: si aborta, cualquier consulta de otro modelo cae con él.» (`sldb/desk/atoms/atom-una-vista-de-todo-el-store-no-puede-depender-de-que-importen-todos-sus-modelos.md:13`)
- **Clase del átomo**: why
- **Fecha**: 2026-10-18
- **Tipo**: principio candidato
- **Razón dada**: «Un store registra modelos de varios paquetes (deskops, pron, el propio repo) y no todos están instalados en cada entorno.»

### A-008
- **Afirmación**: Un consumidor pregunta al store por la API pública, no leyendo sus archivos de índice, porque la forma de esos archivos es interna y cambia.
- **Cita**: «No parsear .sldb/core/store_index.yaml desde otro repo para saber qué modelos hay: su forma es interna y cambia (origin, family). sldb.api.registered_models e is_model_registered (nombre, module:Class o module.Class) y sldb models check son la superficie estable.» (`sldb/desk/atoms/atom-un-consumidor-pregunta-al-store-por-la-api-no-leyendo-sus-archivos-de-índice.md:13`)
- **Clase del átomo**: how_not
- **Fecha**: 2026-10-18
- **Tipo**: principio candidato
- **Razón dada**: «su forma es interna y cambia (origin, family)»

### A-009
- **Afirmación**: Un flag que casi todos los subcomandos aceptan se define una sola vez.
- **Cita**: «No repetir --format por subparser: así fue como models show, models template show y docs update quedaron sin él y lo rechazaban. Se define en un solo lugar (sldb/cli/output_format.py: add_format y emit).» (`sldb/desk/atoms/atom-un-flag-que-casi-todos-los-subcomandos-aceptan-se-define-una-sola-vez.md:13`)
- **Clase del átomo**: how_not
- **Fecha**: 2026-10-18
- **Tipo**: mecanismo
- **Razón dada**: «así fue como models show, models template show y docs update quedaron sin él y lo rechazaban»

### A-010
- **Afirmación**: Una operación de sldb se ancla al store más cercano, no al directorio desde donde se corre.
- **Cita**: «sldb resuelve el contexto desde el store más cercano que encierra el directorio actual (sin contar el global ~/.sldb), salvo un --store explícito: así FAQ, explore, alias y federación leen lo mismo desde la raíz que desde un subdirectorio.» (`sldb/desk/atoms/atom-una-operación-de-sldb-se-ancla-al-store-más-cercano-no-al-directorio-desde-donde-se-corre.md:17`)
- **Clase del átomo**: where
- **Fecha**: 2026-10-18
- **Tipo**: mecanismo
- **Razón dada**: «así FAQ, explore, alias y federación leen lo mismo desde la raíz que desde un subdirectorio»

### A-011
- **Afirmación**: Una lista de fricciones conocidas se poda en el mismo cambio que arregla la fricción.
- **Cita**: «Las secciones de un manual que catalogan problemas conocidos (fricciones, límites) envejecen peor que el resto: el arreglo llega al código y la entrada queda, mandando a los lectores a esquivar algo resuelto. Se poda en el mismo cambio que arregla la fricción y se deja la corrección en la tabla de verificación del manual (§16 en docs/user-manual.md).» (`sldb/desk/atoms/atom-una-lista-de-fricciones-conocidas-se-poda-cuando-la-fricción-se-arregla-en-el-mismo-cambio.md:14`)
- **Clase del átomo**: when
- **Fecha**: 2026-10-18
- **Tipo**: mecanismo
- **Razón dada**: «el arreglo llega al código y la entrada queda, mandando a los lectores a esquivar algo resuelto»

### A-012
- **Afirmación**: El dueño de un field es la sección del template que lo contiene, no la línea donde quedó renderizado; si el mapeo es ambiguo se rechaza entero. (Átomo `how`, fuera del alcance pedido; incluido por duda del extractor porque dice "no mapear es mejor que atribuir mal en silencio".)
- **Cita**: «Si el template tiene más de una sección y el documento tiene más headings que el template (un valor con markdown adentro inyectó headings), el mapeo se rechaza entero en vez de adivinar: no mapear es mejor que atribuir mal en silencio.» (`sldb/desk/atoms/atom-el-dueño-de-un-field-es-la-sección-del-template-que-lo-contiene-no-la-línea-donde-quedó-renderizado.md:17`)
- **Clase del átomo**: how
- **Fecha**: 2026-10-18
- **Tipo**: principio candidato
- **Razón dada**: «una lista expandida, un frontmatter o un valor de varias líneas corren todas las líneas siguientes y hacen que el field caiga en la sección de al lado»

### A-013
- **Afirmación**: Un hash consistente no prueba que el modelo lea el documento: la prueba es reescribirlo y comparar. (Átomo `how`, incluido por duda del extractor, por ser una afirmación sobre qué prueba qué.)
- **Cita**: «Los hashes de sldb firman lo que la extracción devolvió; si el modelo no lee un bloque, el hash queda consistente sobre la extracción pobre y todo pasa. La única prueba de que nada se pierde es comparar el documento con render(extract(texto))» (`sldb/desk/atoms/atom-un-hash-consistente-no-prueba-que-el-modelo-lea-el-documento-la-prueba-es-reescribirlo.md:14`)
- **Clase del átomo**: how
- **Fecha**: 2026-10-18
- **Tipo**: mecanismo
- **Razón dada**: «si el modelo no lee un bloque, el hash queda consistente sobre la extracción pobre y todo pasa»

### A-014
- **Afirmación**: Un log no puede reducirse a una vista si el árbol que mira no guarda el pasado; antes de adelgazar un log hay que decidir dónde vive el pasado.
- **Cita**: «Pero eso solo funciona si el árbol tiene memoria: hoy guarda únicamente los hashes del estado actual, así que los valores del journal son lo único que dice qué cambió. Antes de adelgazar un log hay que decidir dónde vive el pasado (snapshots contenido-direccionados propios, la historia de git, o ninguno); sacarle los valores sin eso borra la historia en vez de moverla.» (`sldb/desk/atoms/atom-un-log-no-puede-reducirse-a-una-vista-si-el-árbol-que-mira-no-guarda-el-pasado.md:16`)
- **Clase del átomo**: why
- **Fecha**: 2026-10-19
- **Tipo**: pregunta abierta
- **Razón dada**: «El journal de sldb guarda los valores antes y después de cada escritura y los mismos hashes que el árbol Merkle ya calcula: es una segunda fuente de verdad.»

### A-015
- **Afirmación**: Un store de sldb son dos directorios hermanos: `.sldb/` versionado y `.sldb_cache/` derivado, ignorado y regenerable; no hay journal, el pasado se le pregunta a git. Decisión del dueño del 2026-10-29.
- **Cita**: «An sldb store is two sibling directories at the repo root: .sldb/ holds store.yaml and core/ (store_index, models, documents) and is versioned in git; .sldb_cache/ holds everything derived (edges, sections, semantic, graphs, caches, locks), is git-ignored and is rebuilt by stores build. There is no journal: the past of a store is asked of git history (sldb docs history).» y «Owner decision of 2026-10-29.» (`sldb/desk/atoms/atom-the-store-is-sldb-versioned-plus-sldb-cache-regenerable-ignored-git-history-is-the-past.md:16`)
- **Clase del átomo**: what
- **Fecha**: 2026-11-04 (primer commit; la decisión citada es del 2026-10-29)
- **Tipo**: decisión
- **Razón dada**: ninguna

### A-016
- **Afirmación**: sldb evalúa reglas declaradas; qué reglas existen, qué es un tipo de tarea y qué significa un gate de workflow lo escriben los consumidores como documentos; lo genérico vive en sldb y lo específico afuera.
- **Cita**: «Which rules exist, what a task type is and what a workflow gate means is authored by consumers such as deskops, as documents in their own desks; sldb only evaluates them, with an explanation, incrementally, and never persists a derived result. Owner decision D1 of 2026-11-04 (desk/drawer/plans/grafo-operable/decisiones.md); the generic evaluator lives in sldb, the specific rules outside it.» (`sldb/desk/atoms/atom-sldb-evaluates-declared-rules-consumers-author-them.md:16`)
- **Clase del átomo**: what
- **Fecha**: 2026-11-04
- **Tipo**: decisión
- **Razón dada**: ninguna

### A-017
- **Afirmación**: Una vista es un documento que declara qué leer y sldb la ejecuta; un hecho que sldb no calcula entra como documento que la vista lee, nunca como proveedor computado en Python.
- **Cita**: «Una vista de sldb es un ViewDoc (el de SV01) con params y sections, sin código» y «Un hecho que sldb no calcula entra como documento que la vista lee, nunca como proveedor computed en Python (DA1).» (`sldb/desk/atoms/atom-una-vista-es-un-documento-que-declara-qué-leer-y-sldb-la-ejecuta.md:15`)
- **Clase del átomo**: what
- **Fecha**: 2026-11-06
- **Tipo**: principio candidato
- **Razón dada**: ninguna

### A-018
- **Afirmación**: Un documento se elige con un selector declarado como datos, y la ambigüedad es un error, nunca una elección silenciosa.
- **Cita**: «sldb elige documentos con un selector declarado como datos, no con código del consumidor» y «con expect='one', ninguno es SLDBDocumentTargetError y varios es AmbiguousSelectionError con los candidatos, nunca una elección silenciosa.» (`sldb/desk/atoms/atom-un-documento-se-elige-con-un-selector-declarado-y-la-ambigüedad-es-un-error.md:16`)
- **Clase del átomo**: what
- **Fecha**: 2026-11-06
- **Tipo**: principio candidato
- **Razón dada**: ninguna

### A-019
- **Afirmación**: La estructura inicial de un store se declara como datos (carpetas y semillas) y no se escribe a mano en el código del consumidor.
- **Cita**: «La estructura inicial de un store (carpetas y archivos semilla) se declara como datos en StoreDeclaration, con folders y seeds, y no se escribe a mano en el código del consumidor.» (`sldb/desk/atoms/atom-la-estructura-inicial-de-un-store-se-declara-como-carpetas-y-semillas.md:16`)
- **Clase del átomo**: what
- **Fecha**: 2026-11-06
- **Tipo**: principio candidato
- **Razón dada**: ninguna

### A-020
- **Afirmación**: El grafo de un proyecto se declara en `store.yaml` como datos, sin callables, y sldb lo construye y lo sirve; un consumidor ya no reescanea el repo.
- **Cita**: «El grafo de proyecto (los nodos que son documentos, rutas trackeadas y superficies no modeladas, y las aristas que salen de sus campos de referencia y menciones) se declara como datos en la configuración project_graph de store.yaml, sin callables, y sldb lo construye, lo memoiza y lo sirve» (`sldb/desk/atoms/atom-el-grafo-de-un-proyecto-se-declara-en-store-yaml-y-sldb-lo-sirve.md:15`)
- **Clase del átomo**: what
- **Fecha**: 2026-11-06
- **Tipo**: mecanismo
- **Razón dada**: ninguna

### A-021
- **Afirmación**: Las referencias entrantes de un documento se consultan y se reescriben en sldb, todo o nada.
- **Cita**: «sldb.api.rewrite_references(store, target, replacement | None) reemplaza o quita esas referencias conservando la forma del valor original, sin dejar huecos ni duplicados en las listas y sin borrar prosa (una mención sin reemplazo se informa en skipped), dentro de una transacción de GD24: todo o nada.» (`sldb/desk/atoms/atom-las-referencias-entrantes-de-un-documento-se-consultan-y-se-reescriben-en-sldb-todo-o-nada.md:16`)
- **Clase del átomo**: what
- **Fecha**: 2026-11-06
- **Tipo**: mecanismo
- **Razón dada**: ninguna

### A-022
- **Afirmación**: Una escritura de varios documentos es atómica: si un cambio falla, se restaura el estado previo; si el rollback falla, lo dice con la lista de rutas sin restaurar en vez de dejar el store a medias en silencio.
- **Cita**: «Toda escritura de sldb que toca más de un documento (sldb.api.transaction, apply_batch, move_document y POST /save de sldb serve) es atómica: si un cambio falla, se restauran los bytes de los archivos, las entradas del índice y los shards (documents, semantic, sections, edges) al estado previo, y el store vuelve a pasar stores check.» y «Si el rollback mismo no puede restaurar algo, levanta RollbackError con la lista de rutas sin restaurar en vez de dejar el store a medias en silencio.» (`sldb/desk/atoms/atom-una-escritura-de-varios-documentos-en-sldb-es-todo-o-nada.md:16`). Cita además «Decisión DA2 del dueño y G4 del plan generalizar-desde-deskops».
- **Clase del átomo**: what
- **Fecha**: 2026-11-06
- **Tipo**: principio candidato
- **Razón dada**: ninguna

### A-023
- **Afirmación**: Un store enlazado ausente es una alerta (no un error) en `stores build` y `build --check`, para que el CI no dependa de tener los repos hermanos al lado.
- **Cita**: «sldb stores build y stores build --check tratan un link declarado cuyo store no existe como alerta build/link-missing (nombre y ruta) y no como error» y «Así el CI de un repo no depende de tener sus repos hermanos al lado (decisión b, revisable).» (`sldb/desk/atoms/atom-un-store-enlazado-ausente-es-alerta-en-stores-build-y-build-check.md:19`)
- **Clase del átomo**: what
- **Fecha**: 2026-11-10
- **Tipo**: decisión
- **Razón dada**: «Así el CI de un repo no depende de tener sus repos hermanos al lado»

### A-024
- **Afirmación**: Un lector que no debe escribir abre el store con `read_store`, que no migra y rechaza un store no preparado; `open_store` sigue siendo la puerta para escribir.
- **Cita**: «sldb.api.read_store(store) resuelve el store igual que open_store pero nunca llama a migrate_store_layout. Si el layout no es canónico (store_is_prepared es False), lanza SLDBStoreError('store not prepared: run `sldb stores update`'). [...] open_store sigue siendo la puerta para escribir.» (`sldb/desk/atoms/atom-un-lector-que-no-debe-escribir-abre-el-store-con-read-store-que-no-migra-y-rechaza-un-store-no-prepa.md:21`)
- **Clase del átomo**: what
- **Fecha**: 2026-11-16
- **Tipo**: mecanismo
- **Razón dada**: ninguna

### A-025
- **Afirmación**: Solo la plantilla del modelo es Jinja; el valor de un campo se renderiza literal y vuelve byte a byte.
- **Cita**: «el valor de un campo nunca se compila como plantilla: llaves, expresiones, comentarios y bloques de Jinja se guardan y vuelven byte a byte.» (`sldb/desk/atoms/atom-solo-la-plantilla-del-modelo-es-jinja-el-valor-de-un-campo-se-renderiza-literal.md:21`)
- **Clase del átomo**: what
- **Fecha**: 2026-11-17
- **Tipo**: principio candidato
- **Razón dada**: ninguna

### A-026
- **Afirmación**: Toda función pública de escritura de `sldb.api` que recibe `actor` lo lleva al sello `sldb.by`, o declara que no registra.
- **Cita**: «una función pública de escritura con parámetro actor lo propaga hasta stamped/stamped_file, así que un documento escrito con actor=X queda con sldb.by = X» y «Las escrituras que no producen un documento firmado (track/untrack, operaciones de modelo, delete_document, escrituras del DAG semántico) lo aceptan por compatibilidad y lo dicen en su docstring: no se registra.» (`sldb/desk/atoms/atom-toda-función-pública-de-escritura-de-sldb-api-que-recibe-actor-lo-lleva-al-sello-sldb-by-o-declara-e.md:22`)
- **Clase del átomo**: what
- **Fecha**: 2026-11-17
- **Tipo**: mecanismo
- **Razón dada**: ninguna

### A-027
- **Afirmación**: El store de sldb es un espacio de trabajo de metadatos (modelos, documentos seguidos, hashes, índices) que no pasa a ser la fuente de verdad del Markdown.
- **Cita**: «An SLDB store is the metadata workspace that registers models, tracks documents, keeps integrity hashes, and materializes semantic or section indexes without becoming the source-of-truth for the Markdown content itself.» (`sldb/docs/atoms/store.atom.md:11`)
- **Clase del átomo**: What It Is (formato antiguo, sin `five_wh_one_plus`)
- **Fecha**: 2026-05-26
- **Tipo**: principio candidato
- **Razón dada**: «It gives SLDB stable names, query surfaces, and integrity checks across many Markdown files.» (`sldb/docs/atoms/store.atom.md:15`)

### A-028
- **Afirmación**: Un documento trackeado es un archivo Markdown registrado en un store con un nombre lógico corto y un modelo; el seguimiento da identidad lógica estable en lugar de solo la ruta.
- **Cita**: «A tracked document is one Markdown file that has been registered in a store under a short logical name and associated with one registered SLDB model.» (`sldb/docs/atoms/tracked-document.atom.md:11`)
- **Clase del átomo**: What It Is (formato antiguo)
- **Fecha**: 2026-05-26
- **Tipo**: principio candidato
- **Razón dada**: «Tracking is what lets SLDB talk about a document by stable logical identity instead of only by physical file path.» (`sldb/docs/atoms/tracked-document.atom.md:15`)

### A-029
- **Afirmación**: La búsqueda física (nombres y estructura concretos) y la semántica (etiquetas y significado derivado) son dos capas que sldb mantiene a la vez.
- **Cita**: «`physical` search means searching concrete names and structure such as file paths, tracked doc names, field paths, section titles, and physical anchors. `semantic` search means searching explicit semantic tags and derived meaning such as document or section concepts.» (`sldb/docs/atoms/semantic-vs-physical.atom.md:11`)
- **Clase del átomo**: What It Is (formato antiguo)
- **Fecha**: 2026-05-26
- **Tipo**: mecanismo
- **Razón dada**: «Users often know either a path-like token or a meaning-like concept, but not both. SLDB keeps both layers available so navigation can work from structure or from meaning.» (`sldb/docs/atoms/semantic-vs-physical.atom.md:15`)

### A-030
- **Afirmación**: sldb es dueño de la capa de texto y KGDB de la capa de grafo; mezclarlas dificulta ubicar bien las funciones.
- **Cita**: «The text layer and graph layer are complementary but different parts of the knowledge system. In this architecture, SLDB owns the text layer and KGDB owns the graph layer.» (`sldb/docs/atoms/text-layer-vs-graph-layer.atom.md:11`)
- **Clase del átomo**: What It Is (formato antiguo)
- **Fecha**: 2026-06-19
- **Tipo**: principio candidato
- **Razón dada**: «If the layers blur together, authored document truth, structural query, composition, traversal, and inference become hard to place correctly.» (`sldb/docs/atoms/text-layer-vs-graph-layer.atom.md:15`). Duda del extractor: choca con J-022 y J-068 (el motor es dueño de todo el grafo); ver Contradicciones. No sé si KGDB sigue siendo el nombre de algo vigente.

### A-031
- **Afirmación**: El texto estructurado tiene partes con bordes estables, roles reconocibles y relaciones interpretables; sin estructura la composición se vuelve concatenación de cadenas.
- **Cita**: «Structured text is human-readable text whose parts have stable boundaries, recognizable roles, and interpretable relationships.» (`sldb/docs/atoms/structured-text.atom.md:11`)
- **Clase del átomo**: What It Is (formato antiguo)
- **Fecha**: 2026-06-19
- **Tipo**: principio candidato
- **Razón dada**: «Without structure, documents collapse into opaque prose blobs and composition becomes string concatenation.» (`sldb/docs/atoms/structured-text.atom.md:15`)

### A-032
- **Afirmación**: Un diagrama útil responde una pregunta principal a un nivel de abstracción; mezclar todo lo vuelve un volcado visual.
- **Cita**: «A useful architecture diagram should answer one main question at one level of abstraction. When a single diagram mixes system boundaries, module inventory, classes, and execution flow, it stops being an explanatory view and becomes a visual dump.» (`sldb/docs/atoms/one-question-per-diagram.atom.md:11`)
- **Clase del átomo**: What It Is (formato antiguo; el propio átomo lo llama "principle" en "Where It Lives", línea 27)
- **Fecha**: 2026-08-18
- **Tipo**: principio candidato
- **Razón dada**: «Oversized mixed-abstraction diagrams create reading noise. They hide the real structure, make onboarding harder» (`sldb/docs/atoms/one-question-per-diagram.atom.md:15`). Duda del extractor: es de diagramas, no de sldb como tal. El `AGENTS.md` del workspace dice que los diagramas se dibujan en `graph_ui`

### A-033
- **Afirmación**: Cada campo, subcampo e ítem de lista de cada documento seguido se nombra y se alcanza por una dirección, sin abrir el Markdown; es el contrato sobre el que deben construir los consumidores.
- **Cita**: «The address space is how every field, subfield and list item of every tracked document is named and reached without opening its Markdown. A structural address is `st.{Model}.<doc>.<field>`, extended by key into dict subfields and by position into list items or table rows (`tasks.0.title`)» (`sldb/docs/atoms/address-space.atom.md:12`)
- **Clase del átomo**: What It Is (formato antiguo)
- **Fecha**: 2026-09-08
- **Tipo**: mecanismo
- **Razón dada**: «Without addresses the store is only an integrity index and every consumer re-parses Markdown by hand. […] This is the contract downstream tools should build on instead of loading and filtering payloads themselves.» (`sldb/docs/atoms/address-space.atom.md:16`). Duda del extractor: la dirección por posición de ítems es lo que `sala/…/sldb.md:534-537` (J-057) llama mal implementado

### A-034
- **Afirmación**: El caché de ejecución usa la cadena de hashes como árbol de Merkle: lee el store una vez por cambio y desciende solo donde un hash cambió.
- **Cita**: «The runtime cache is how sldb reads a store once per change instead of once per query, using the hash chain as the Merkle tree it is. `hash_a` says whether anything changed, a model's `hash_b` whether that model did, a document's `hash_c` whether that document did; a read descends only where a hash moved» (`sldb/docs/atoms/runtime-cache.atom.md:11`)
- **Clase del átomo**: What It Is (formato antiguo; en este archivo no hay sección "Why It Matters")
- **Fecha**: 2026-09-08
- **Tipo**: mecanismo
- **Razón dada**: ninguna (el átomo no tiene "Why It Matters")

## Contradicciones vistas

1. **Qué es sldb.** `sldb/desk/drawer/plans/spec-de-producto-de-sldb/README.md:51-52` y `sldb/docs/spec/principios/metodologia.md:7-8` registran que sldb se definió como "un grafo de documentos Markdown", y JP lo rechazó: «eso está pesimo» (`sala/2026-11-25-planificacion/sldb.md:555-556`, J-072). En la línea de los átomos viejos de `sldb/docs/atoms/`, el store es un "metadata workspace" sobre Markdown (A-027) y el modelo es la frontera que convierte Markdown libre en documento tipado (`sldb/docs/atoms/structurednldoc-model.atom.md:15`, no carda). JP dice después que el modelo es "consecuencia" y no principio (J-048) y que sldb puede escribir código (J-066). Los átomos de `docs/atoms/` precedieron a esas palabras: no están corregidos.
2. **Dueño del grafo.** A-030 (`sldb/docs/atoms/text-layer-vs-graph-layer.atom.md:11`): SLDB es dueño de la capa de texto y KGDB de la capa de grafo. JP: el motor es dueño de todo el grafo (J-022) y sldb adopta un motor externo (J-068). Además A-005 cancela el retiro de `runtime/edges` el 2026-10-18 porque ahí vive la semántica del grafo; J-022 y J-068 apuntan a que el motor la asume. Son dos autoridades distintas (átomo del orden 6 frente a JP del orden 1): gana JP.
3. **D4 y D5.** `sala/2026-11-25-planificacion/sldb.md:120-121` dice «JP no las cerró», el 231 las pasa a pendientes (J-013), el 408 recoge la respuesta de JP «Esto lo definimos ayer, sí» (J-014) y la portada del spec dice «confirmado el 2026-11-26» (J-015). El orden en el archivo es cronológico y la última palabra es de JP: sí a las dos. Duda del extractor: la cita de JP no nombra D4 ni D5; es la anotación junto a la pregunta 5 de `sldb-decisiones-pendientes.md:51-54`.
4. **Daemon y hooks.** JP: «el uso de pre y post-hooks podría evitarnos el daemon» (J-023, `sldb.md:411`). El mismo día JP aclara que no es uno u otro, sino etapas (J-038, `sldb.md:451-456`). La segunda reemplaza a la primera.
5. **Store como clase de grafos.** «el store es una clase de grafos nomas» (J-049, `sldb.md:510`) frente a «store no es que vaya a ser una clase de grafos en abstracto, al final es todo clojure nomas» (J-050, `sldb.md:521-522`). Corrección posterior de JP. A la vez J-053 dice que Clojure no es parte de este refactor.
6. **"El modelo no tiene página de objeto" frente a "las páginas se conservan".** J-051 (`sldb.md:512-515`, `decisiones/el-kernel-sigue-la-logica-de-kimun.md:31-36`) y J-052 (`sldb.md:518-520`: «se absorben»). La segunda corrige a la primera en cuanto a que las 17 páginas se conservan; cómo se absorbe cada una es lectura sin confirmar del agente.
7. **Persistencia: "falta definir" frente a "ya está definido".** J-049: «nos falta definir persistencia» (26-11). J-076: «eso ya está definido» (27-11) en respuesta a «forma de la puerta de persistencia y qué queda como caché». Y `sldb/docs/spec/mecanismos/anillos.md:36-37` dice: «El anillo 0b tiene una sola puerta de persistencia y una sola puerta de grafo. Hoy no existen como tales.» Duda del extractor: no queda registrado qué documento define la persistencia.
8. **Tomar una transición.** Lectura del agente (J-018, `sldb.md:357-360`): es cambiar un nodo con una arista como permiso. JP: «me falta contexto pa esto» y después «ahí falta una lógica de máquina de estado» (J-035). La lectura del agente no se confirmó.
9. **Qué es "el spec".** Lectura del agente (J-033, `sldb.md:423-425`): la especificación del producto, sin saber qué documento es. JP responde «D» (J-034): un documento que no existe todavía. La respuesta de JP reemplaza a la lectura.
10. **"Revisa kimun" como "evaluar kimun".** J-045 (`sldb.md:495`: «revisa kimun y copia ese comportamiento») frente a la lectura del agente, que lo tomó como evaluar kimun («Error mío anotado», `sldb.md:509`). Luego JP sí dijo «vamos a evaluar llevar kimun como core de sldb» (J-046) y J-082 lo dejó diferido. Entre J-046 y J-053 hay tensión: evaluar kimun como core frente a "no estamos haciendo aun el paso del kernel kimun a sldb".
11. **Librería o CLI para specIR.** J-007 y J-008 (11-25): por el CLI. J-060 (26-11): no se decide todavía. J-061 (26-11 tarde): queda sin efecto lo del 25-11 y lo resuelve sldb. El `specir.md:273-275` además dice que el agente de specIR propuso librería y JP respondió CLI.
12. **Estado del ADR de dirección única.** `sldb.md:31-35` (el plan decía `accepted` y JP solo aprobó la idea) frente a J-013 (JP: borrador). El 408 vuelve a dejar D4 y D5 decididas. J-004, J-013 y J-014 forman una cadena: la última prevalece solo para D4/D5; el resto sigue borrador.
13. **Contenido de los anillos.** J-012 (`ejes-y-anillos-de-operaciones/README.md:95-101`): anillo 1 incluye "derivar y refrescar" y hashes y detección de mutaciones; anillo 2 es "levantar, revisar la salud, migrar". `sldb/docs/spec/mecanismos/anillos.md:11-16`: refrescar está en el anillo 2, "identidad y hash como propiedad del nodo" en 0b y la detección de mutaciones en 1, y el anillo 0 se divide en 0a y 0b. El segundo es el que JP confirmó con "demosle" (J-074), pero el reparto no es palabra suya.
14. **Almacén y pasado.** A-015 (`sldb/desk/atoms/atom-the-store-is-sldb-versioned-…:16`): «There is no journal: the past of a store is asked of git history»; A-014 (`sldb/desk/atoms/atom-un-log-no-puede-reducirse-…:16`) describe un journal que guarda antes y después y dice que el árbol no guarda el pasado. Dos átomos del orden 6 con 15 días de diferencia (primer commit 2026-10-19 y 2026-11-04). Duda del extractor: A-015 puede reemplazar a A-014, pero ninguno lo dice.
15. **Qué se guarda en `.sldb_cache`.** A-015 dice que `.sldb_cache/` guarda todo lo derivado y es regenerable. `sldb/docs/spec/README.md:195-196` verifica que los padres y equivalencias de tags declarados a mano viven solo en `.sldb_cache/semantic_dag.yaml` y se pierden al borrar la caché; y la decisión de kimun (`sldb/docs/spec/decisiones/el-kernel-sigue-la-logica-de-kimun.md:70`, origen "dueño (núcleo 3.2)") los pone en el store versionado. Esto es un hecho de implementación contra un átomo, y el átomo no se actualizó.
16. **Un hecho que sldb no calcula.** A-017: «nunca como proveedor computed en Python». J-067 (27-11): «algunos valores hasheados pueden venir de ejecutar algo y anchorear su resultado». Posible tensión; el agente lo marca como "sin diseñar aquí" (`spec-de-producto-de-sldb/README.md:153`).
17. **Lo genérico va en sldb.** J-036 (JP) y A-016 (decisión D1 del dueño del 2026-11-04: evaluador genérico en sldb, reglas específicas afuera) coinciden; no es contradicción, pero JP no cita D1.
18. **Dirección: nombrar frente a identificar.** J-005 (JP: dos formas de nombrar, independientes del lugar en disco) y J-056 (lectura del agente: la dirección nombra, el id identifica; JP no objetó). Duda del extractor: no queda claro si el id es una tercera cosa o es la dirección estructural; `sldb/docs/spec/decisiones/el-kernel-sigue-la-logica-de-kimun.md:56` dice «Un id propio que nace al marcarlo y no cambia» con origen «dueño (identidad no es hash ni lugar); id opaco: concilio».

## Lo que no leí

- De `sala/2026-11-25-planificacion/`: `concilio-agy.md` (59 KB), `concilio-codex.md`, `robocop2.md`, `scion.md`, `marcado.md`, `deskops-conciliacion.md`, `00-coordinador.md`, `coordinador-brief.md` y `plan-conjunto.md` solo se recorrieron por grep de "JP" y de citas entre comillas; no los leí enteros. `deskops.md`, `specir.md` y `graph_ui.md` los leí solo en los tramos citados y en un grep de "JP"; puede haber palabras de JP sobre sldb que no aparecieron en el grep. `sldb-pedido-al-despacho.md` lo leí en las líneas 30-70, 180-205 y por grep.
- `sala/2026-11-25-planificacion/traspaso-johanes/` (corridas de subagentes: `runs/…`) y `deskops-conciliacion-evidencia/` (evidencia del merge de deskops): no los abrí; son registros de ejecución y evidencia de otro trabajo, y solo cuentan 5 apariciones de "JP" en un `input.md` que no leí.
- `sldb/desk/atoms/`: de los 123 átomos leí los 10 `why` y `how_not`, 12 `what` y el `where` y `when` carda (A-010, A-011, A-015 a A-026) y 2 `how` (A-012 y A-013), más una lectura rápida de otros 8 `how` para decidir si incluirlos (`el-path-guardado…`, `el-store-depende…`, `agregar-un-campo…`, `lo-que-el-código-dice…`, `sldb-responde…`, `un-escaneo-por-documento…`, `una-escritura-por-campos…`, `incomplete-se-retira…`); no los carda. Quedan sin carda por la regla del encargo: 64 `how`, 31 `what`, 2 `where`. Los títulos de esos 97 los vi en el listado, pero no leí su `## Answer`, salvo los citados. Por ejemplo `atom-el-store-depende-del-resto-de-sldb-solo-por-costuras-y-un-test-lo-hace-cumplir.md` (how) y `atom-el-path-guardado-de-un-modelo-es-una-pista-model-ref-es-la-identidad.md` (how) dicen cosas sobre identidad y fronteras y quizá merezcan ficha.
- `sldb/desk/atoms/tag-namespaces.yaml`: no lo abrí (no es un átomo).
- `sldb/docs/atoms/`: no carda `ast-view`, `compose-vs-recover`, `model-reference`, `payload-inputs`, `predicate-links`, `structurednldoc-model` (leí su contenido); son definiciones del uso de la CLI, no afirmaciones de por qué o cómo debe ser sldb. `structurednldoc-model.atom.md:15` se cita en Contradicciones pero no tiene ficha.
- Las provenance de los átomos (`docs/architecture/*.md`, planes del desk, `runs/subagents/…`): no las seguí; la cita se queda en lo que dice el átomo.
- No ejecuté ningún comando de `sldb` ni de `deskops`. Usé git solo en modo lectura (`git log --diff-filter=A`) para fechar los átomos.
- Fechas: los archivos de la sala no traen hora, y el texto de sldb.md mezcla las secciones del 25, 26 y 27 de noviembre. El orden dentro de cada día en este archivo sigue el del documento fuente; no lo he podido verificar.
- Doble paráfrasis: varias fichas J (por ejemplo J-013, J-016, J-034) dependen de una frase del agente que resume lo que JP dijo; no tengo la grabación ni el mensaje original de JP.
