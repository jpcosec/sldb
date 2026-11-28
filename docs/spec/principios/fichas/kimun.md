# Fichas de kimun

Pasos 1 y 2 de `../metodologia.md`, grupo de fuentes: el proyecto hermano kimun (`/home/jp/proyectos/kimun`, solo lectura). Extracción sin interpretar: ninguna ficha concluye qué es un principio de sldb. Todas las rutas son relativas a `/home/jp/proyectos/kimun`. Los números de línea son los del archivo en esa ruta, comprobados con `cat -n`.

Convenciones de la columna «Quién lo dice»:

- **dueño (textual)**: texto entre «» o comillas que el documento atribuye al dueño como cita literal.
- **dueño (resumido por el documento)**: el documento dice «corrección/precisión/aclaración del dueño» pero la redacción es del equipo, no una cita. No se sube a textual.
- **concilio / equipo / agente**: inferencia de agentes. kimun la marca así en varios lugares (por ejemplo `14-juego-del-lenguaje.md:49-50`, `:476-477`) y se conserva esa marca.
- «JP» y «el dueño» son la misma persona en los documentos de kimun.

## Inventario

Fechas: las del documento si las declara; si no, `git log -1 --format=%ad --date=short -- <archivo>` (fecha del último commit, que puede ser posterior a la redacción). Orden de autoridad según `../metodologia.md`: 1 palabras del dueño textuales; 2 núcleo de kimun; 5 propuestas y borradores. Un mismo archivo puede mezclar órdenes; se indica por sección.

| ruta (bajo `kimun/`) | fecha | quién lo escribió (según el documento) | estado (según el propio documento) | orden |
|---|---|---|---|---|
| `docs/v2/00-nucleo.md` | 2026-10-09 (redacción, l.5-6); último commit 2026-11-15 | «Claude y Astra en tres rondas» (l.5-6); el README dice que «resume y ordena lo que el dueño fijó; no agrega decisiones» (`docs/v2/README.md:17-18`) | vigente; nombra D-G como abierta; D0 ya no abierta desde 2026-11-15 (l.37) | 2 (por decisión del dueño de este trabajo); por autoría es resumen de agentes |
| `docs/v2/01-orden-filosofico.md` | 2026-08-29 conversación de diseño (l.20); correcciones 2026-10-09 y 2026-11-14; último commit 2026-11-15 | sin autor nombrado | parcialmente reemplazado: l.3-16 declaran superadas §2 y §4.3 (identidad = contenido/hash o lugar) y revisado el principio 1 de §4 | 2 (con partes superadas) |
| `docs/v2/14-juego-del-lenguaje.md` | borrador 2026-10-08; reordenado 2026-11-15; cabeceras 2026-11-14 y 2026-11-15; último commit 2026-11-16 | cabeceras de 2026-11-14: «Corrección/Precisión/Aclaración del dueño» (resumidas); §1 «Son del dueño» (l.89); §21 contrato D0: concilio (l.49-50) | vigente («borrador estable»), con partes marcadas «EN REVISIÓN (`D-G`)» (§5, decisiones 24 y 31) y §10/§17 como registro histórico | 2; las citas del dueño dentro valen 1 solo si son textuales (casi ninguna lo es) |
| `docs/v2/drafts/fuentes-identidad.md` | 2026-10-09 | sin autor nombrado (reúne fuentes) | borrador: «No decide: reúne lo que dicen las fuentes» (l.5); §5 es una decisión que luego quedó sustituida | §4 = 1 (citas entre comillas del dueño, no «»); resto 5 |
| `docs/v2/drafts/sesion-2026-10-08-09.md` | 2026-10-08/09 | sin autor nombrado | «Bitácora… No es autoridad» (l.3) | 5 (cita al dueño parafraseado) |
| `docs/v2/drafts/sesion-2026-11-15.md` | 2026-11-15 y 2026-11-16 | citas del dueño textuales; «Lectura» = equipo/coordinador (l.4-5) | borrador de sesión, pero el README lo declara «lo vigente para la dirección» (`docs/v2/README.md:7-12`) | 1 (citas «»); las «Lectura» son 5 |
| `docs/v2/drafts/diseno-nucleo-sldb.md` | 2026-11-17 | «Borrador de Claude (coordinador)» (l.3) | borrador; «elecciones mías, no decisiones del dueño» (l.9-10); reemplaza la versión del 2026-11-16 | §1 = 1 (citas «»); resto 5 |
| `docs/v2/drafts/preguntas-abiertas.md` | 2026-10-09; podado 2026-11-16 | equipo; citas del dueño en la tabla «Cerradas» | borrador, «no autoritativo» según `docs/v2/README.md:60` | 5 (citas 1) |
| `docs/v2/README.md` | al día 2026-11-16 | sin autor | índice y tabla de autoridad; vigente | 5 (describe autoridad) |
| `README.md` | 2026-11-16 | sin autor | «kimun is being re-architected; there is no published release» (l.18) | 5 |
| `docs/v2/02-sustrato-computacional.md` (hojeado) | 2026-11-15 | sin autor | vigente como descripción del kernel implementado; l.3-11 declaran que `id = H(contenido)` ya no es la identidad objetivo | 2/7 (describe implementación) |
| `docs/v2/05-estado.md` (leí la tabla de decisiones completa, l.1-162) | 2026-10-09, nota 2026-11-16 | decisiones 1-47 sin autor nombrado; 48-56 «del dueño» con citas; §4 «elecciones del coordinador» | vigente; marca EN REVISIÓN las decisiones 24 y 31 | 4/5 (tabla de decisiones), citas 1 |
| `docs/v2/07-modelos-como-nodos.md` (hojeado) | 2026-11-16 | sin autor | «Superado en lo conceptual por 14 §18 y 16» (l.3-7); describe lo implementado | 5 |
| `docs/v2/16-modelos-como-subgrafos.md` (hojeado) | 2026-11-16 | sin autor | «especificación de diseño objetivo»; implementación M1a parcial (l.3-8) | 5 |
| `docs/v2/04-superficie-markdown.md` (hojeado) | 2026-11-16 | sin autor | vigente, perfil SLDB-MD | 5 |
| `docs/v2/12-ecosistema-y-pendientes.md` (hojeado: notas de cabecera y filas D0, K1, RS1, C2) | 2026-10-09, notas 2026-11-15/16 | sin autor | inventario de pendientes (última prioridad en la tabla de autoridad, `docs/v2/README.md:36`) | 5 |
| `docs/v2/drafts/capa-g-dudas.md` | 2026-10-08/09 | sin autor | «Borrador de trabajo, no autoridad» (l.3) | 5 («correcciones del dueño, textuales en espíritu», no literales) |
| `docs/v2/drafts/ids-desde-matrix.md` | 2026-10-09 | sin autor | «No es autoridad» (l.3); su propuesta de IDs-por-lugar quedó sustituida | 5 |
| `docs/v2/drafts/nucleo-{astra,claude,critica-*,revision-astra}.md` (solo cabeceras) | 2026-10-09 | Astra / Claude | borradores de las tres rondas que produjeron `00-nucleo.md` | 5 |
| `docs/v2/drafts/plan-producto.md` (l.1-60 y grep) | 2026-11-16 | coordinador; «aprobado por el dueño el 2026-11-16» (l.1) | borrador vigente para la dirección | 5 |
| `docs/v2/drafts/traspaso-2026-11-17.md` (l.1-30, 105-180 y grep) | 2026-11-17 | «Claude (sesión coordinadora)» (l.3) | traspaso; «varias secciones quedaron viejas» (l.7) | 5 (citas 1) |
| `docs/v2/drafts/diseno-declaraciones.md` | 2026-11-15/16 | «Borrador de Claude» (l.3) | borrador; «Nada de esto está probado» (l.5) | 5 |
| `docs/v2/drafts/diseno-evaluar.md`, `diseno-generar.md`, `diseno-leer.md` (solo cabeceras y grep de «») | 2026-11-16 | Claude (coordinador) | borradores, «elecciones mías» | 5 |

## Fichas

### A. `00-nucleo.md` (proposiciones numeradas)

**Nota general para K-001 a K-040.** Cada proposición de `00-nucleo` la redactaron agentes (Claude y Astra, `00-nucleo.md:5-6`); el README dice que «no agrega decisiones» y que «resume y ordena lo que el dueño fijó» (`docs/v2/README.md:17-18`). Por eso «Quién lo dice» es «agentes (Claude y Astra), resumiendo lo fijado por el dueño» salvo que la propia proposición cite al dueño. La fuente de cada proposición no se indica proposición por proposición en `00`: duda del extractor sobre cuáles son textuales del dueño; ninguna lo es literalmente.

**K-001**
- **Afirmación**: el núcleo de kimun es lo que, si cambia, hace que kimun deje de ser kimun; no describe implementación ni backlog.
- **Cita**: «Lo que, si cambia, hace que kimun deje de ser kimun. Una página, en proposiciones al modo del *Tractatus*: cada número decimal comenta al anterior. No describe implementación ni backlog» (`docs/v2/00-nucleo.md:3-5`)
- **Quién lo dice**: agentes (Claude y Astra).
- **Fecha**: 2026-10-09 (redacción), l.5-6.
- **Tipo**: principio candidato (criterio de qué cuenta como núcleo).
- **Razón dada**: ninguna.

**K-002**
- **Afirmación**: el conocimiento de kimun consiste en proposiciones `(R A B)` en contexto.
- **Cita**: «El conocimiento de kimun consiste en proposiciones `(R A B)` en contexto.» (`docs/v2/00-nucleo.md:9`)
- **Quién lo dice**: agentes (Claude y Astra). El «límite declarado por el dueño» dice «conocimiento = colección de proposiciones `(R A B)`» (`docs/v2/14-juego-del-lenguaje.md:62-63`), resumido por el documento.
- **Fecha**: 2026-10-09.
- **Tipo**: principio candidato.
- **Razón dada**: ninguna en la proposición.

**K-003**
- **Afirmación**: las cosas no significan solas; significan por sus relaciones.
- **Cita**: «Las cosas no significan solas; significan por sus relaciones.» (`docs/v2/00-nucleo.md:11`)
- **Quién lo dice**: agentes; remite al Tractatus 1.1 y 3.3 (`docs/v2/drafts/nucleo-claude.md:5`) y a Matrix (`docs/v2/drafts/fuentes-identidad.md:36-41`). El dueño dice, citado: «lo importante no es el nodo mismo, son sus relaciones» (`docs/v2/drafts/sesion-2026-11-15.md:51-52`), ver K-118.
- **Fecha**: 2026-10-09.
- **Tipo**: principio candidato.
- **Razón dada**: ninguna.

**K-004**
- **Afirmación**: no hay hechos ni símbolos universales; toda proposición pertenece a un contexto, que fija el álgebra de `R` y el sentido de `A` y `B`.
- **Cita**: «No hay hechos ni símbolos universales: toda proposición pertenece a un contexto, y el contexto fija el álgebra de `R` y el sentido de `A` y `B`.» (`docs/v2/00-nucleo.md:13`)
- **Quién lo dice**: agentes. En `14 §1 P2` se llama «para el dueño, "el principio 1 de todo": rige sobre los demás» (`docs/v2/14-juego-del-lenguaje.md:95-96`), sin cita textual (ver K-049).
- **Fecha**: 2026-10-09.
- **Tipo**: principio candidato.
- **Razón dada**: ninguna en `00`; en `14` P3, el ejemplo: `comparte` es transitiva en «el agua comparte liquidez con la bencina» y no en «Juan comparte con Pedro» (`14-juego-del-lenguaje.md:102-104`).

**K-005**
- **Afirmación**: relaciones, términos y contextos ocupan lugares en jerarquías; cruzar de un contexto a otro exige una correspondencia justificada.
- **Cita**: «Cruzar de un contexto a otro exige una correspondencia justificada.» (`docs/v2/00-nucleo.md:15`)
- **Quién lo dice**: agentes.
- **Fecha**: 2026-10-09.
- **Tipo**: principio candidato.
- **Razón dada**: ninguna.

**K-006**
- **Afirmación**: la misma forma proposicional en dos fuentes conserva sus contextos y procedencias; relacionarlas es explícito.
- **Cita**: «La misma forma proposicional en dos fuentes conserva sus contextos y procedencias; relacionarlas es explícito.» (`docs/v2/00-nucleo.md:17`)
- **Quién lo dice**: agentes. Apoyo en Matrix: «The same `(R a b)` asserted in two articles yields two facts in two contexts» (`docs/v2/drafts/fuentes-identidad.md:73-76`), cita de F5, no del dueño.
- **Fecha**: 2026-10-09.
- **Tipo**: principio candidato.
- **Razón dada**: «Collapsing them into one global cell destroys exactly the structure that disambiguates» (fuentes-identidad.md:75-76, cita de Matrix).

**K-007**
- **Afirmación**: kimun trata texto, código y otros artefactos como conocimiento a partir de su estructura (AST-first).
- **Cita**: «Kimun trata texto, código y otros artefactos como conocimiento a partir de su estructura (AST-first).» (`docs/v2/00-nucleo.md:19`)
- **Quién lo dice**: agentes; `14` lo da como «Límite declarado por el dueño: motor AST-first para tratar texto, código y otros archivos como conocimiento» (`14-juego-del-lenguaje.md:62-63`), resumido.
- **Fecha**: 2026-10-08/09.
- **Tipo**: principio candidato.
- **Razón dada**: ninguna.

**K-008**
- **Afirmación**: el documento es una de las formas en que se organiza lo estructurado; reconocer conocimiento no exige someter las fuentes a una plantilla previa.
- **Cita**: «reconocer conocimiento no exige someter las fuentes a una plantilla previa» (`docs/v2/00-nucleo.md:21`)
- **Quién lo dice**: agentes (Astra propuso la frase; `docs/v2/drafts/nucleo-critica-claude.md` la recoge).
- **Fecha**: 2026-10-09.
- **Tipo**: principio candidato.
- **Razón dada**: ninguna (la crítica de Claude dice que es «identidad pura (contra el template de v1)», `nucleo-critica-claude.md`, línea de «Lo que tomo de Astra», punto 2).

**K-009**
- **Afirmación**: el conocimiento se forma desde fuentes estructuradas y principios explícitos, recibidos por instrucción o desde las fuentes.
- **Cita**: «El conocimiento se forma desde fuentes estructuradas y principios explícitos, recibidos por instrucción o desde las fuentes.» (`docs/v2/00-nucleo.md:23`)
- **Quién lo dice**: agentes; equivalente a `14 P1`.
- **Fecha**: 2026-10-09.
- **Tipo**: principio candidato.
- **Razón dada**: ninguna.

**K-010**
- **Afirmación**: un anchor es un vínculo verificable entre un conocimiento y su soporte en una fuente, sea un lugar en su estructura o una evaluación sobre ella; vincula hacia afuera al ingerir y al proyectar.
- **Cita**: «Un anchor es un vínculo verificable entre un conocimiento y su soporte en una fuente, sea un lugar en su estructura o una evaluación sobre ella; vincula hacia afuera al ingerir y al proyectar.» (`docs/v2/00-nucleo.md:25`)
- **Quién lo dice**: agentes. La idea «ingesta o proyección (que al fin son lo mismo)» está entre comillas como dicho del dueño en `fuentes-identidad.md:115-116` (ver K-105).
- **Fecha**: 2026-10-09.
- **Tipo**: principio candidato (definición).
- **Razón dada**: ninguna.

**K-011**
- **Afirmación**: si el soporte muta o desaparece, se revisa lo que depende de él; si se pierde soporte, se declara; ninguna pérdida de soporte se oculta.
- **Cita**: «Si el soporte muta o desaparece, se revisa lo que depende de él; si se pierde soporte, se declara. Ninguna pérdida de soporte se oculta.» (`docs/v2/00-nucleo.md:27`)
- **Quién lo dice**: agentes; el origen es dueño (resumido): «si se borra un ID estructural que soporta un claim de conocimiento, se declara» (`fuentes-identidad.md:118-119`, ver K-105). Astra pidió matizar que «una mutación no implica necesariamente pérdida de soporte» (`docs/v2/drafts/nucleo-revision-astra.md`, §1).
- **Fecha**: 2026-10-09.
- **Tipo**: principio candidato (obligación).
- **Razón dada**: «Lo importante es la **transparencia**» (fuentes-identidad.md:118).

**K-012**
- **Afirmación**: la revisión reconcilia todas las dependencias afectadas, sin recalcular lo independiente.
- **Cita**: «La revisión reconcilia todas las dependencias afectadas, sin recalcular lo independiente.» (`docs/v2/00-nucleo.md:29`)
- **Quién lo dice**: agentes.
- **Fecha**: 2026-10-09.
- **Tipo**: principio candidato.
- **Razón dada**: ninguna (en `14 §20` punto 2: «para reconciliar localmente sin recalcular el resto», l.313-316).

**K-013**
- **Afirmación**: el signo no es el símbolo.
- **Cita**: «El signo no es el símbolo.» (`docs/v2/00-nucleo.md:31`)
- **Quién lo dice**: agentes; fuente filosófica (TLP 3.32, 3.326 en `fuentes-identidad.md:45-50`).
- **Fecha**: 2026-10-09.
- **Tipo**: principio candidato.
- **Razón dada**: ninguna en `00`.

**K-014**
- **Afirmación**: el signo es lo perceptible; el símbolo es una posición en un espacio lógico dentro de un contexto; igualar cadenas no identifica símbolos.
- **Cita**: «El signo es lo perceptible; el símbolo es una posición en un espacio lógico, dentro de un contexto. Igualar cadenas no identifica símbolos.» (`docs/v2/00-nucleo.md:33`)
- **Quién lo dice**: agentes.
- **Fecha**: 2026-10-09.
- **Tipo**: principio candidato.
- **Razón dada**: ninguna (Matrix: identidad entre contextos «nunca coincidencia de strings», `fuentes-identidad.md:68-70`).

**K-015**
- **Afirmación**: un símbolo nace en el contexto de su fuente; extender su alcance o declararlo equivalente a otro es curaduría explícita.
- **Cita**: «Un símbolo nace en el contexto de su fuente; extender su alcance o declararlo equivalente a otro es curaduría explícita.» (`docs/v2/00-nucleo.md:35`)
- **Quién lo dice**: agentes; origen: dueño (comillas, 2026-10-09) «Un símbolo nuevo nace en el contexto del documento; subirlo de contexto o declararlo `equivalent` es curaduría.» (`fuentes-identidad.md:121-122`, ver K-106).
- **Fecha**: 2026-10-09.
- **Tipo**: principio candidato.
- **Razón dada**: ninguna.

**K-016**
- **Afirmación**: una huella verifica cambios, no determina significado ni equivalencia; la identidad de la unidad es propia, acuñada al marcarla, y no es su huella ni su anclaje en la topología.
- **Cita**: «una huella verifica cambios, no determina significado ni equivalencia. El lugar contextual de un símbolo es relación y evidencia, no identidad: la identidad de la unidad es propia, acuñada al marcarla, y no es su huella ni su anclaje en la topología (corrección del dueño del 2026-11-14, que sustituye «identidad = lugar»; `14 §21`)» (`docs/v2/00-nucleo.md:37`)
- **Quién lo dice**: dueño (resumido por el documento, corrección del 2026-11-14) para «no es huella ni anclaje»; la parte «propia, acuñada al marcarla» es contrato derivado por el concilio (el mismo l.37: «sus reglas son inferencias del concilio, no palabras del dueño»).
- **Fecha**: 2026-11-14 (corrección), 2026-11-15 (D0).
- **Tipo**: decisión (parte dueño) / principio candidato (parte concilio).
- **Razón dada**: ninguna en la proposición; ver K-100 y K-108.

**K-017**
- **Afirmación**: D0 ya no es pregunta abierta; la identidad y continuidad de las unidades en S-M es el contrato de `14 §21`, derivado por el concilio de las premisas del dueño; queda su implementación (K1).
- **Cita**: «**D0 (ya no abierta, 2026-11-15):** la identidad y continuidad de las unidades en S–M es el contrato de `14 §21`, que el concilio derivó de las premisas del dueño (sus reglas son inferencias del concilio, no palabras del dueño…)» (`docs/v2/00-nucleo.md:37`)
- **Quién lo dice**: concilio (marca explícita de que no es del dueño).
- **Fecha**: 2026-11-15.
- **Tipo**: decisión (estado del contrato) / hecho de implementación pendiente (K1).
- **Razón dada**: ninguna.

**K-018**
- **Afirmación**: lo anterior no fija nada de la capa G; cómo se relacionan y evalúan los símbolos entre contextos sigue en `D-G` y `G1`.
- **Cita**: «Esto no fija nada de la capa G: cómo se relacionan y evalúan los símbolos entre contextos sigue en `D-G` y `G1`.» (`docs/v2/00-nucleo.md:37`)
- **Quién lo dice**: agentes.
- **Fecha**: 2026-11-15.
- **Tipo**: pregunta abierta.
- **Razón dada**: ninguna.

**K-019**
- **Afirmación**: el conocimiento se evalúa dentro de su mundo y su justificación debe poder recorrerse.
- **Cita**: «El conocimiento se evalúa dentro de su mundo, y su justificación debe poder recorrerse.» (`docs/v2/00-nucleo.md:39`)
- **Quién lo dice**: agentes; equivale a `P7`: «Toda respuesta puede trazarse hasta su justificación» (`14-juego-del-lenguaje.md:118-119`).
- **Fecha**: 2026-10-09.
- **Tipo**: principio candidato.
- **Razón dada**: ninguna.

**K-020**
- **Afirmación**: la evaluación de la verdad presupone esclarecer el sentido en su contexto (*sinnvoll*, *sinnlos*, *unsinnig*).
- **Cita**: «La evaluación de la verdad presupone esclarecer el sentido en su contexto: *sinnvoll*, *sinnlos* o *unsinnig*.» (`docs/v2/00-nucleo.md:41`)
- **Quién lo dice**: agentes.
- **Fecha**: 2026-10-09.
- **Tipo**: principio candidato.
- **Razón dada**: ninguna.

**K-021**
- **Afirmación**: sentido y verdad son cuestiones distintas; si «anclado / derivado» es el eje de la verdad o el soporte junto a un valor operacional está abierto (D-G).
- **Cita**: «Sentido y verdad son cuestiones distintas. **D-G, abierta:** si «anclado / derivado» es el eje de la verdad o expresa el soporte junto a un valor operacional de verdad.» (`docs/v2/00-nucleo.md:43`)
- **Quién lo dice**: agentes; la parte abierta está marcada como decisión abierta del dueño (l.3-4).
- **Fecha**: 2026-10-09.
- **Tipo**: pregunta abierta.
- **Razón dada**: ninguna.

**K-022**
- **Afirmación**: registrar una afirmación (humana o de un modelo) no basta para establecerla; semejanza y coocurrencia no sustituyen una proposición justificada; ningún motor confiere autoridad por producir un resultado.
- **Cita**: «Registrar una afirmación, humana o producida por un modelo, no basta para establecerla; la semejanza y la coocurrencia tampoco sustituyen una proposición justificada. Ningún motor confiere autoridad por el solo hecho de producir un resultado.» (`docs/v2/00-nucleo.md:45`)
- **Quién lo dice**: agentes; apoyo en `14`: «el LLM no decide verdad» (l.373-374) y «co-ocurrencia ≠ `(R A B)`» (l.134-135).
- **Fecha**: 2026-10-09.
- **Tipo**: principio candidato.
- **Razón dada**: ninguna en `00`. Tensión con decisión 35 (humano autoridad máxima): ver Contradicciones C-07.

**K-023**
- **Afirmación**: una contradicción dentro de un contexto se señala y exige desambiguación o corrección explícita.
- **Cita**: «Una contradicción dentro de un contexto se señala y exige desambiguación o corrección explícita.» (`docs/v2/00-nucleo.md:47`)
- **Quién lo dice**: agentes; equivale a `P4` de `14` (ver K-068).
- **Fecha**: 2026-10-09.
- **Tipo**: principio candidato.
- **Razón dada**: ninguna.

**K-024**
- **Afirmación**: los modelos expresan formas estables de estructura y conocimiento; el anclaje y la generación tienen modelos distintos.
- **Cita**: «Los modelos expresan formas estables de estructura y conocimiento; el anclaje y la generación tienen modelos distintos.» (`docs/v2/00-nucleo.md:49`)
- **Quién lo dice**: agentes; `14 §18` lo llama «Principio del dueño (decisiones 41–42)» (`14-juego-del-lenguaje.md:227`), resumido.
- **Fecha**: 2026-10-08/09.
- **Tipo**: principio candidato.
- **Razón dada**: ninguna en `00` (ver K-088).

**K-025**
- **Afirmación**: todo documento es instancia de una clase; lo que no calza se expresa por especialización.
- **Cita**: «Todo documento es instancia de una clase; lo que no calza se expresa por especialización.» (`docs/v2/00-nucleo.md:51`)
- **Quién lo dice**: agentes.
- **Fecha**: 2026-10-09.
- **Tipo**: principio candidato.
- **Razón dada**: ninguna.

**K-026**
- **Afirmación**: una clase cambiada es otra clase; sus instancias siguen perteneciendo a la clase original hasta su reclasificación explícita.
- **Cita**: «Una clase cambiada es otra clase; sus instancias siguen perteneciendo a la clase original hasta su reclasificación explícita.» (`docs/v2/00-nucleo.md:53`)
- **Quién lo dice**: agentes.
- **Fecha**: 2026-10-09.
- **Tipo**: principio candidato.
- **Razón dada**: ninguna.

**K-027**
- **Afirmación**: el modelo de anclaje selecciona qué estructura soporta conocimiento; no todo lo expresado se vuelve conocimiento registrado.
- **Cita**: «El modelo de anclaje selecciona qué estructura soporta conocimiento; no todo lo expresado se vuelve conocimiento registrado.» (`docs/v2/00-nucleo.md:55`)
- **Quién lo dice**: agentes.
- **Fecha**: 2026-10-09.
- **Tipo**: principio candidato.
- **Razón dada**: ninguna.

**K-028**
- **Afirmación**: el modelo de generación produce expresiones desde el conocimiento; una misma comprensión admite muchas, sin prometer recuperar una única.
- **Cita**: «El modelo de generación produce expresiones desde el conocimiento; una misma comprensión admite muchas, sin prometer recuperar una única.» (`docs/v2/00-nucleo.md:57`)
- **Quién lo dice**: agentes.
- **Fecha**: 2026-10-09.
- **Tipo**: principio candidato.
- **Razón dada**: ninguna.

**K-029**
- **Afirmación**: cada cosa conserva la autoridad que corresponde a su origen.
- **Cita**: «Cada cosa conserva la autoridad que corresponde a su origen.» (`docs/v2/00-nucleo.md:59`)
- **Quién lo dice**: agentes.
- **Fecha**: 2026-10-09.
- **Tipo**: principio candidato.
- **Razón dada**: ninguna.

**K-030**
- **Afirmación**: la fuente responde por lo que contiene; el conocimiento propio del grafo responde desde el grafo; una expresión generada depende de sus datos y de su modelo de generación.
- **Cita**: «La fuente responde por lo que contiene; el conocimiento propio del grafo responde desde el grafo; una expresión generada depende de sus datos y de su modelo de generación.» (`docs/v2/00-nucleo.md:61`)
- **Quién lo dice**: agentes.
- **Fecha**: 2026-10-09.
- **Tipo**: principio candidato.
- **Razón dada**: ninguna. Nota: «depende de sus datos» choca con el giro posterior «materializaciones desde modelos» (ver C-03).

**K-031**
- **Afirmación**: kimun conserva su conocimiento propio y los vínculos para verificar su dependencia del ambiente; no conserva una copia del ambiente como respaldo.
- **Cita**: «Kimun conserva su conocimiento propio y los vínculos necesarios para verificar su dependencia del ambiente; no conserva una copia del ambiente como respaldo.» (`docs/v2/00-nucleo.md:63`)
- **Quién lo dice**: agentes; origen dueño (resumido): «no se guarda una copia verbatim "por si acaso"» (`14-juego-del-lenguaje.md:198-200`).
- **Fecha**: 2026-10-09.
- **Tipo**: principio candidato (obligación negativa).
- **Razón dada**: en `14`: «Los hashes existen para **detectar mutaciones sin guardar el contenido**» (l.198-199).

**K-032**
- **Afirmación**: lo reconstruible puede descartarse sin perder conocimiento propio ni procedencia, y nunca adquiere autoridad por sí mismo.
- **Cita**: «Lo reconstruible puede descartarse sin perder conocimiento propio ni procedencia, y nunca adquiere autoridad por sí mismo.» (`docs/v2/00-nucleo.md:65`)
- **Quién lo dice**: agentes; coincide con `01 §4` principio 5 (K-043) y con `14 §19` «derivado: se recalcula… y se puede borrar sin perder conocimiento» (l.190).
- **Fecha**: 2026-10-09.
- **Tipo**: principio candidato.
- **Razón dada**: ninguna.

**K-033**
- **Afirmación**: los cambios del registro propio se registran sin reescribir su historia.
- **Cita**: «Los cambios del registro propio se registran sin reescribir su historia.» (`docs/v2/00-nucleo.md:67`)
- **Quién lo dice**: agentes.
- **Fecha**: 2026-10-09.
- **Tipo**: principio candidato. Duda del extractor: el dueño dijo luego que el journal y los planes «sobran» y que la historia la lleva git (`sesion-2026-11-15.md:114-125`, K-125); 00:67 no fue revisado.
- **Razón dada**: ninguna.

**K-034**
- **Afirmación**: Clojure es el lenguaje constitutivo de kimun.
- **Cita**: «Clojure es el lenguaje constitutivo de kimun.» (`docs/v2/00-nucleo.md:69`)
- **Quién lo dice**: agentes; origen dueño: «Clojure por ser un lisp» como límite fijado en la sesión 2026-10-08 (`docs/v2/drafts/sesion-2026-10-08-09.md:12-13`, parafraseado) y «Límite declarado por el dueño: … Clojure» (`14-juego-del-lenguaje.md:62-63`).
- **Fecha**: 2026-10-08.
- **Tipo**: decisión.
- **Razón dada**: en la sesión: «Clojure por ser un lisp» (sesion-2026-10-08-09.md:13); en el dueño textual: «la gracia de usar un flavour de lisp en vez de otra cosa, la homoiconicidad» (`sesion-2026-11-15.md:44-46`, K-117). Duda del extractor: para sldb (Python) esta proposición es de implementación (la prueba 2 de la metodología distingue «homoiconicidad» de «Clojure»; no se decide aquí).

**K-035**
- **Afirmación**: las formas de las instrucciones pueden tratarse como datos: declarar estructuras y operar sobre ellas comparten un mismo lenguaje.
- **Cita**: «Las formas de sus instrucciones pueden tratarse como datos: declarar estructuras y operar sobre ellas comparten un mismo lenguaje.» (`docs/v2/00-nucleo.md:71`)
- **Quién lo dice**: agentes; el dueño responde a un diseño que lo preguntaba: «¿Te contestaste solo o no?» (`sesion-2026-11-15.md:171-172`) y el equipo lee que «son Clojure que corre: `00-nucleo 7.1`» (l.172, texto de la bitácora).
- **Fecha**: 2026-10-09; 2026-11-15.
- **Tipo**: principio candidato.
- **Razón dada**: ninguna.

### B. `01-orden-filosofico.md`

**K-036**
- **Afirmación**: las afirmaciones de §2 y §4.3 que equiparan identidad del nodo con contenido/hash o con lugar quedan superadas; la unidad es un nodo con identidad propia cuya definición positiva sigue abierta.
- **Cita**: «las afirmaciones de §2 y §4.3 que equiparan identidad del nodo con contenido/hash o con lugar quedan superadas. La unidad es un nodo con identidad propia cuya definición positiva sigue abierta.» (`docs/v2/01-orden-filosofico.md:3-6`)
- **Quién lo dice**: dueño (resumido por el documento, «Corrección del dueño, 2026-11-14»).
- **Fecha**: 2026-11-14.
- **Tipo**: decisión.
- **Razón dada**: ninguna.

**K-037**
- **Afirmación**: v1 era una capa de persistencia sobre Markdown y por eso necesitaba round-trip exacto; v2 cambia el objeto: la unidad es el lenguaje estructurado a cualquier escala, no el documento.
- **Cita**: «La unidad no es el documento sino **el lenguaje estructurado a cualquier escala**: documento, sección, párrafo, oración, símbolo.» (`docs/v2/01-orden-filosofico.md:31-34`) y «Un documento pasa a ser una de las muchas formas de indexar ese lenguaje.» (l.36)
- **Quién lo dice**: sin atribución explícita (documento sin autor; fuentes: conversación de diseño del 2026-08-29, l.20). Duda del extractor: no se puede decir que sea del dueño.
- **Fecha**: 2026-08-29 (conversación) / documento 2026-11-15.
- **Tipo**: principio candidato.
- **Razón dada**: v1 necesitaba round-trip exacto porque «el archivo era a la vez superficie de trabajo y almacenamiento» (l.26-28).

**K-038**
- **Afirmación**: «El nodo es el símbolo, no el signo»: muchos signos, un símbolo; un nodo está indexado por distintos árboles.
- **Cita**: «**el nodo es el símbolo, no el signo**. El grafo no tiene un nodo "el cielo es azul en el texto A"; tiene un nodo "el cielo es azul" que A, B, C y Z referencian.» (`docs/v2/01-orden-filosofico.md:50-53`)
- **Quién lo dice**: sin atribución (parte del §2 que el encabezado declara superada en lo de identidad por contenido/lugar).
- **Fecha**: 2026-08-29.
- **Tipo**: principio candidato. Duda del extractor: `14 §21` regla 4 (l.450-453) dice que dos marcas son dos unidades aunque lo leído sea idéntico, lo que parece chocar con «muchos signos → un símbolo» a nivel de unidad (ver C-09).
- **Razón dada**: «La consecuencia arquitectónica es directa» desde la definición signo/símbolo (l.50).

**K-039**
- **Afirmación**: S, M y G son tres clases de nodo y tres familias de índice sobre un mismo pool, no tres almacenes.
- **Cita**: «Las tres capas comparten **un mismo pool de nodos**. S, M y G no son tres almacenes que se exportan entre sí» (`docs/v2/01-orden-filosofico.md:66-68`)
- **Quién lo dice**: sin atribución.
- **Fecha**: documento 2026-11-15.
- **Tipo**: decisión (revisada por `14 §19`, tres capas: caché / store estable / grafo; ver K-057 y C-04).
- **Razón dada**: «en v2 un índice G es *otro árbol* sobre el mismo pool» (l.68-69).

**K-040**
- **Afirmación**: principio 1 de §4: el pool de nodos es la fuente de verdad; ningún formato externo es autoridad.
- **Cita**: «**El pool de nodos es la fuente de verdad.** Ningún formato externo (Markdown, Lisp, YAML, PDF) es autoridad. Todo se parsea hacia el pool y se proyecta desde él.» (`docs/v2/01-orden-filosofico.md:73-75`)
- **Quién lo dice**: sin atribución. Revisado: `14 §2` «La autoridad **se parte por clase**; ya no hay una sola fuente de verdad» (`14-juego-del-lenguaje.md:207`) y `01:12-14`.
- **Fecha**: 2026-08-29; revisado 2026-10-09.
- **Tipo**: decisión reemplazada.
- **Razón dada**: ninguna.

**K-041**
- **Afirmación**: principio 2 de §4: nada existente se modifica; toda mutación produce una revisión nueva con transacción, actor, motor y provenance.
- **Cita**: «**Nada existente se modifica.** Toda mutación produce una revisión nueva con transacción, actor, motor y provenance.» (`docs/v2/01-orden-filosofico.md:76-77`)
- **Quién lo dice**: sin atribución.
- **Fecha**: documento 2026-11-15.
- **Tipo**: principio candidato / mecanismo. Duda del extractor: `00 6.4` dice algo parecido para el registro propio; `drafts/sesion-2026-11-15.md:114-125` y `12 §1` difieren «rehacer git» (revisiones, log): ver C-05.
- **Razón dada**: ninguna.

**K-042**
- **Afirmación**: principio 3 de §4: la identidad de un nodo es su contenido; la identidad a través de ediciones no es identidad sino sucesión, y se registra, no se adivina.
- **Cita**: «**La identidad de un nodo es su contenido.** Dos signos idénticos son el mismo nodo… La identidad *a través de ediciones* no es identidad: es **sucesión**, y se registra, no se adivina.» (`docs/v2/01-orden-filosofico.md:77-79`)
- **Quién lo dice**: sin atribución. El dueño (2026-10-09, comillas): «La identidad de un nodo es su contenido, pero en el sentido **semántico**, NO en el sentido hash» (`fuentes-identidad.md:109-110`, K-103); superado en su lectura hash (01:3-6, 01:12-16).
- **Fecha**: 2026-08-29; revisado 2026-10-09 y 2026-11-14.
- **Tipo**: decisión revisada.
- **Razón dada**: ninguna.

**K-043**
- **Afirmación**: principio 5 de §4: lo derivado es reconstruible y no tiene autoridad (índices, caches, embeddings, proyecciones, parses).
- **Cita**: «**Lo derivado es reconstruible y no tiene autoridad.** Índices, caches, embeddings, proyecciones, parses lingüísticos: todo se recalcula desde el log y el pool.» (`docs/v2/01-orden-filosofico.md:83-84`)
- **Quién lo dice**: sin atribución.
- **Fecha**: documento 2026-11-15.
- **Tipo**: principio candidato. Matiz: «desde el log y el pool» queda sustituido por «fuente + contrato» en `14 §19` (l.190).
- **Razón dada**: ninguna.

**K-044**
- **Afirmación**: principio 6 de §4: lo determinista es canónico; lo que sale de un motor es proyección; lo que afirma alguien es transacción.
- **Cita**: «**Lo determinista es canónico; lo que sale de un motor es proyección; lo que afirma alguien es transacción.**» (`docs/v2/01-orden-filosofico.md:85-88`)
- **Quién lo dice**: sin atribución.
- **Fecha**: documento 2026-11-15.
- **Tipo**: principio candidato.
- **Razón dada**: «Sintaxis, morfología y extracción de hechos dependen de un motor y una versión. Una relación afirmada por un humano o un agente tiene autor.» (l.86-88)

**K-045**
- **Afirmación**: principio 7 de §4: la herramienta sabe sus límites; no todo lenguaje estructurado es dato tratable; las regiones opacas se conservan y se anclan por evidencia pero no se operan.
- **Cita**: «**La herramienta sabe sus límites.** No todo lenguaje estructurado es dato tratable… las regiones opacas se conservan y se anclan por evidencia, pero no se operan.» (`docs/v2/01-orden-filosofico.md:89-91`)
- **Quién lo dice**: sin atribución.
- **Fecha**: documento 2026-11-15.
- **Tipo**: principio candidato.
- **Razón dada**: ninguna.

**K-046**
- **Afirmación**: la reversibilidad del modelo canónico sobre las superficies se va a romper y el diseño debe asumirlo; lo que hay que exigir en su lugar es transparencia y detección de mutaciones.
- **Cita**: «La reversibilidad del modelo canónico sobre las superficies **se va a romper**, y el diseño debe asumirlo en vez de prometerla» (`docs/v2/01-orden-filosofico.md:95-96`); «Lo que hay que exigir en lugar de reversibilidad es **transparencia** ("qué está anclado en qué") y **detección de mutaciones**.» (l.112-113)
- **Quién lo dice**: sin atribución.
- **Fecha**: documento 2026-11-15.
- **Tipo**: principio candidato.
- **Razón dada**: «M → S: **nunca es una inversa.** Un símbolo tiene N signos; elegir uno es generar» (l.103-104). Garantía que sustituye a round-trip exacto: «Reversible en S, trazable a través de S → M → G, generativo de vuelta» (l.110).

**K-047**
- **Afirmación**: los estados de anclaje `drifted` y `orphan` son eventos que deben convertirse en registros nuevos en S; la detección de mutaciones es la señal que cierra el bucle de mantenimiento del conocimiento.
- **Cita**: «La detección de mutaciones no es solo integridad; es la señal que cierra el bucle de mantenimiento del conocimiento.» (`docs/v2/01-orden-filosofico.md:154-156`)
- **Quién lo dice**: sin atribución. Conecta con la cabecera de `14`: kimun cumple «función de sistema nervioso» (`14-juego-del-lenguaje.md:4-6`, dueño resumido).
- **Fecha**: documento 2026-11-15.
- **Tipo**: principio candidato.
- **Razón dada**: ninguna.

**K-048**
- **Afirmación**: v2 retira «round-trip exacto de Markdown», «documento como raíz de autoridad», «Lisp como metalenguaje separado» y «Rust como lenguaje del kernel».
- **Cita**: «"Round-trip exacto de Markdown" y "árbol sintáctico lossless (Rowan)" como requisito del kernel: se sustituyen por la garantía de §5.» (`docs/v2/01-orden-filosofico.md:135-136`); «"Documento" como raíz de autoridad: pasa a ser un tipo de árbol-índice.» (l.139)
- **Quién lo dice**: sin atribución.
- **Fecha**: documento 2026-11-15.
- **Tipo**: decisión.
- **Razón dada**: ninguna.

### C. `14-juego-del-lenguaje.md`: cabeceras y §1 (principios rectores)

**K-049**
- **Afirmación**: kimun cumple una función de sistema nervioso en un sistema autopoiético de conocimiento: sensoriza documentos y código, detecta mutaciones de topología y eventualmente acciones; Merkle es el mecanismo de sensorización.
- **Cita**: «Kimun cumple una función de sistema nervioso en un sistema autopoiético de conocimiento: sensoriza documentos y código, detecta mutaciones de topología y, eventualmente, acciones, para permitir regulación y otras acciones. Merkle es el mecanismo de sensorización.» (`docs/v2/14-juego-del-lenguaje.md:4-6`)
- **Quién lo dice**: dueño (resumido por el documento: «Corrección del dueño, 2026-11-14»).
- **Fecha**: 2026-11-14.
- **Tipo**: decisión / definición de qué es kimun.
- **Razón dada**: «para permitir regulación y otras acciones».

**K-050**
- **Afirmación**: la identidad del nodo no es el hash ni su anclaje estructural en la topología; debe permitir identificar topologías marcadas y seguir sus cambios en el tiempo con niveles de abstracción.
- **Cita**: «La identidad del nodo **no es el hash ni su anclaje estructural en la topología**. Debe permitir identificar las topologías marcadas y seguir sus cambios en el tiempo, con niveles de abstracción.» (`docs/v2/14-juego-del-lenguaje.md:7-9`)
- **Quién lo dice**: dueño (resumido por el documento).
- **Fecha**: 2026-11-14.
- **Tipo**: decisión.
- **Razón dada**: ninguna aquí; ver K-100 («qué quedó zanjado»).

**K-051**
- **Afirmación**: la definición y representación técnica de la identidad siguen por elaborar; esto sustituye «identidad = lugar» y no aprueba CAS, UUID ni otra codificación.
- **Cita**: «Su definición y representación técnica siguen por elaborar; esto sustituye la propuesta de §21 «identidad = lugar» y no aprueba CAS, UUID ni otra codificación.» (`docs/v2/14-juego-del-lenguaje.md:9-10`)
- **Quién lo dice**: dueño (resumido) / equipo (la restricción «no aprueba CAS, UUID»). Duda del extractor: no se distingue qué parte es del dueño. Luego `§21` l.386-387 dice que «el formato del id es una decisión técnica del equipo».
- **Fecha**: 2026-11-14.
- **Tipo**: decisión / pregunta abierta (representación).
- **Razón dada**: ninguna.

**K-052**
- **Afirmación**: las verificaciones requeridas son (1) lo marcado no cambió respecto de la huella registrada, afirmación que deja de sostenerse ante una mutación; (2) si se incorpora marcar ejecuciones, verificar la verdad del resultado.
- **Cita**: «(1) lo marcado no cambió respecto de la huella registrada, afirmación que deja de sostenerse ante una mutación; (2) si se incorpora marcar ejecuciones, verificar la verdad del resultado. El contrato preciso de ejecuciones queda por especificar.» (`docs/v2/14-juego-del-lenguaje.md:11-13`)
- **Quién lo dice**: dueño (resumido).
- **Fecha**: 2026-11-14.
- **Tipo**: decisión / pregunta abierta (ejecuciones).
- **Razón dada**: ninguna.

**K-053**
- **Afirmación**: el trabajo actual está entre S (texto como signo) y M (desacople estructural/semántico); solo con esa base se aborda G, el conocimiento; no se fija lógica de verdad de G.
- **Cita**: «El trabajo actual está entre **S (texto como signo) y M (desacople estructural/semántico)**; solo con esa base se aborda G, el conocimiento. Esta corrección no fija una lógica de verdad de G.» (`docs/v2/14-juego-del-lenguaje.md:14-15`)
- **Quién lo dice**: dueño (resumido).
- **Fecha**: 2026-11-14.
- **Tipo**: decisión (orden de trabajo).
- **Razón dada**: ninguna (cf. P12 «Tierra firme», K-075).

**K-054**
- **Afirmación**: la unidad es un nodo con identidad propia, un espacio mínimo donde convergen varias dimensiones; su valor viene de las relaciones declarables (jerárquicas, horizontales, métricas y/o recursivas).
- **Cita**: «La unidad es un **nodo con identidad propia**, un espacio mínimo donde convergen varias dimensiones. Su valor proviene de las relaciones que pueden declararse sobre ella: jerárquicas, horizontales, métricas y/o recursivas (herencia, temporales, secuenciales).» (`docs/v2/14-juego-del-lenguaje.md:19-21`)
- **Quién lo dice**: dueño (resumido: «Precisión posterior del dueño, 2026-11-14»).
- **Fecha**: 2026-11-14.
- **Tipo**: decisión.
- **Razón dada**: «Su valor proviene de las relaciones…».

**K-055**
- **Afirmación**: el sistema está concebido para trabajar con LLMs: cada unidad tiene sentido relacional discreto, semántico y estructural, además de embeddings continuos.
- **Cita**: «El sistema está concebido para trabajar con LLMs: cada unidad tiene sentido relacional discreto, semántico y estructural, además de **embeddings continuos**.» (`docs/v2/14-juego-del-lenguaje.md:22-23`)
- **Quién lo dice**: dueño (resumido).
- **Fecha**: 2026-11-14.
- **Tipo**: decisión.
- **Razón dada**: ninguna.

**K-056**
- **Afirmación**: autopoiesis y VSM aplican al sistema, no a la unidad; se retira la propuesta del concilio de que cada unidad fuera una elaboración/pregunta con ciclo propio de revisión.
- **Cita**: «**Autopoiesis y VSM aplican al sistema, no a la unidad**; la unidad permite recursión. Queda retirada como definición general la propuesta del concilio que exigía a cada unidad ser una elaboración/pregunta con ciclo propio de revisión.» (`docs/v2/14-juego-del-lenguaje.md:24-26`)
- **Quién lo dice**: dueño (resumido); la propuesta retirada era del concilio.
- **Fecha**: 2026-11-14.
- **Tipo**: decisión.
- **Razón dada**: ninguna.

**K-057**
- **Afirmación**: el dueño propone un daemon cuya única función es el heartbeat para recalcular señales; el sistema es asíncrono; los contratos operativos siguen por especificar y «esta dirección no implica implementación».
- **Cita**: «El dueño propone un **daemon cuya única función es el heartbeat para recalcular señales**: un momento de autopercepción. El sistema es asíncrono» (`docs/v2/14-juego-del-lenguaje.md:27-29`)
- **Quién lo dice**: dueño (resumido).
- **Fecha**: 2026-11-14.
- **Tipo**: decisión / pregunta abierta (contratos).
- **Razón dada**: ninguna.

**K-058**
- **Afirmación**: «Realidad y hecho son cosas distintas»: dos etapas, (1) anchoring y (2) el hecho detectado; el valor de verdad está en la relación con la realidad.
- **Cita**: ««Realidad y hecho son cosas distintas»: **(1) anchoring; (2) el hecho detectado**. El valor de verdad de una proposición está en su relación con la realidad.» (`docs/v2/14-juego-del-lenguaje.md:33-35`)
- **Quién lo dice**: dueño; la frase entre «» («Realidad y hecho son cosas distintas») es cita textual dentro de una aclaración resumida por el documento. El resto, resumido.
- **Fecha**: 2026-11-14.
- **Tipo**: decisión.
- **Razón dada**: ninguna.

**K-059**
- **Afirmación**: `(R A B)` donde `R` relaciona hechos `A` y `B`; esa recursión es el modelo de kimun, no transcripción literal del *Tractatus*.
- **Cita**: «El dueño propone representar una proposición como `(R A B)`, donde `R` relaciona hechos `A` y `B`; esa recursión es el modelo de kimun, no una transcripción literal del *Tractatus*.» (`docs/v2/14-juego-del-lenguaje.md:35-38`)
- **Quién lo dice**: dueño (resumido).
- **Fecha**: 2026-11-14.
- **Tipo**: decisión. Duda del extractor: la base de la recursión queda abierta («un store finito no puede cumplir a la vez…», l.538-540).
- **Razón dada**: ninguna.

**K-060**
- **Afirmación**: la huella comprueba la vigencia del anchor; no fija por sí sola la verdad del hecho; Zettelkasten orienta la separación entre referencia a la fuente y ficha direccionable.
- **Cita**: «La huella comprueba vigencia del anchor; no fija por sí sola la verdad del hecho.» (`docs/v2/14-juego-del-lenguaje.md:39-40`)
- **Quién lo dice**: dueño (resumido).
- **Fecha**: 2026-11-14.
- **Tipo**: principio candidato.
- **Razón dada**: «Zettelkasten orienta la separación entre referencia a la fuente y ficha direccionable que participa en una red de vínculos» (l.38-40).

**K-061**
- **Afirmación**: D0 no es pregunta pendiente al dueño; el concilio derivó el contrato de identidad y continuidad de las premisas fijadas; sus reglas son inferencias del concilio, no texto del dueño.
- **Cita**: «Sus reglas son inferencias del concilio, no texto del dueño.» (`docs/v2/14-juego-del-lenguaje.md:49-50`) y «**Actualización 2026-11-15 — D0 no es una pregunta pendiente al dueño.**» (l.46)
- **Quién lo dice**: equipo/concilio (marca explícita). Contexto: «El dueño corrigió al concilio: las premisas de identidad ya estaban fijadas… no hay que pedírselas otra vez» (`docs/v2/drafts/preguntas-abiertas.md:26-31`).
- **Fecha**: 2026-11-15.
- **Tipo**: decisión (de proceso).
- **Razón dada**: «Las tres notas de arriba ya fijan las premisas.» (14:46-47)

**K-062**
- **Afirmación**: la autoridad del documento: 14 revisa `01 §4.1`, `07`, `11 §1` y `12 §3`; mientras no se integren, «este gana»; no toca las decisiones 1-20 de `05`.
- **Cita**: «Mientras esas revisiones no se integren en sus documentos, este gana (`docs/v2/README.md`). **No toca** las decisiones 1–20 de `05`» (`docs/v2/14-juego-del-lenguaje.md:59-61`)
- **Quién lo dice**: equipo.
- **Fecha**: 2026-11-15 (reordenado).
- **Tipo**: decisión (regla de autoridad). Ver C-02.
- **Razón dada**: ninguna.

**K-063**
- **Afirmación**: límite declarado por el dueño: motor AST-first para tratar texto, código y otros archivos como conocimiento; conocimiento = colección de proposiciones `(R A B)`; Clojure.
- **Cita**: «Límite declarado por el dueño: motor AST-first para tratar texto, código y otros archivos como conocimiento; conocimiento = colección de proposiciones `(R A B)`; Clojure.» (`docs/v2/14-juego-del-lenguaje.md:62-63`)
- **Quién lo dice**: dueño (resumido por el documento, no entre «»). Su origen: «El dueño encargó **cerrar todo** con un límite: no volver atrás respecto del spec original de kimun» (`sesion-2026-10-08-09.md:10-12`).
- **Fecha**: 2026-10-08.
- **Tipo**: decisión.
- **Razón dada**: «no volver atrás respecto del spec original de kimun» (sesion-2026-10-08-09.md:10-11).

**K-064**
- **Afirmación**: los principios rectores P1-P15 «son del dueño; el resto del documento los despliega».
- **Cita**: «Son del dueño; el resto del documento los despliega. Reúne los doce principios iniciales (`P1–P12`) y los tres principios de la adenda 2026-10-08 (`P13–P15`), ya conciliados con las decisiones `34–38`.» (`docs/v2/14-juego-del-lenguaje.md:89-90`)
- **Quién lo dice**: dueño (atribución del documento, redacción del equipo, no textual). Duda del extractor: no hay cita literal de ningún P en kimun; cada P es redacción de agentes.
- **Fecha**: 2026-10-08/09.
- **Tipo**: principio candidato (conjunto).
- **Razón dada**: ninguna.

**K-065**
- **Afirmación**: P1 Juego del lenguaje: el grafo es una estructura simbólica evaluable sobre un mundo de conocimiento; evalúa «su realidad» contra principios que llegan por instrucción o por ingesta de documentos marcados `source`.
- **Cita**: «El grafo es una estructura simbólica evaluable sobre un mundo de conocimiento. Evalúa "su realidad" contra principios rectores que llegan por **instrucción** al grafo o por **ingesta de documentos marcados como `source`**.» (`docs/v2/14-juego-del-lenguaje.md:92-94`)
- **Quién lo dice**: dueño (atribución del documento, §1 l.89).
- **Fecha**: 2026-10-08.
- **Tipo**: principio candidato.
- **Razón dada**: ninguna.

**K-066**
- **Afirmación**: P2 Todo es contextual: no hay hechos ni símbolos universales; los contextos son ruteables entre sí solo por proyecciones y equivalencias promovidas, nunca por coincidencia de cadenas.
- **Cita**: «Todo es contextual (para el dueño, "el principio 1 de todo": rige sobre los demás). No hay hechos ni símbolos universales… Los contextos son **ruteables** entre sí por proyecciones y equivalencias promovidas, nunca por coincidencia de cadenas.» (`docs/v2/14-juego-del-lenguaje.md:95-98`)
- **Quién lo dice**: dueño (atribución; la frase «el principio 1 de todo» va entre comillas dentro del texto, sin fuente literal).
- **Fecha**: 2026-10-08.
- **Tipo**: principio candidato.
- **Razón dada**: ninguna.

**K-067**
- **Afirmación**: P3 `(R A B)` por conveniencia, con jerarquía: `R`, `A`, `B` son instancias de árboles jerárquicos; las propiedades algebraicas de `R` dependen del contexto.
- **Cita**: «Representamos todo como `(R A B)`, pero `R`, `A` y `B` son instancias de árboles jerárquicos… Las propiedades algebraicas de `R` (transitiva, conmutativa, biyectiva…) **dependen del contexto**» (`docs/v2/14-juego-del-lenguaje.md:99-103`)
- **Quién lo dice**: dueño (atribución).
- **Fecha**: 2026-10-08.
- **Tipo**: principio candidato.
- **Razón dada**: ejemplo: `comparte` es transitiva en «el agua comparte liquidez con la bencina» y no en «Juan comparte con Pedro» (l.103-104).

**K-068**
- **Afirmación**: P4 Sin contradicciones dentro de un contexto: si dos fuentes chocan en un mismo contexto, queda marcado como conflicto lógico y se pide desambiguación; nunca se resuelve en silencio.
- **Cita**: «Si dos fuentes chocan en un mismo contexto, queda **marcado como conflicto lógico** y el sistema pide desambiguación: contextos distintos, o una fuente equivocada. Nunca se resuelve en silencio.» (`docs/v2/14-juego-del-lenguaje.md:105-108`)
- **Quién lo dice**: dueño (atribución).
- **Fecha**: 2026-10-08.
- **Tipo**: principio candidato.
- **Razón dada**: «La estructura no admite errores lógicos internos (categorías de sentido)» (l.105-106).

**K-069**
- **Afirmación**: P5 Anchors con hash: cada anchor lleva la huella del source evaluado; si el source cambia, la huella deja de sostener vigencia y lo derivado o anclado entra en reconciliación.
- **Cita**: «Los punteros del grafo sobre la base documental son *anchors*; cada uno lleva la huella del source evaluado. Si el source cambia, la huella deja de sostener vigencia y lo derivado o anclado entra en reconciliación.» (`docs/v2/14-juego-del-lenguaje.md:109-111`)
- **Quién lo dice**: dueño (atribución).
- **Fecha**: 2026-10-08.
- **Tipo**: principio candidato.
- **Razón dada**: ninguna.

**K-070**
- **Afirmación**: P6 Indexación estructural completa: el documento se indexa estructuralmente (tree-sitter), delimitando qué se trackea; «El LLM no inventa: archiva».
- **Cita**: «Sobre ese anclaje emergen las clasificaciones y proyecciones semánticas. **El LLM no inventa: archiva.**» (`docs/v2/14-juego-del-lenguaje.md:114-116`)
- **Quién lo dice**: dueño (atribución).
- **Fecha**: 2026-10-08.
- **Tipo**: principio candidato.
- **Razón dada**: ninguna.

**K-071**
- **Afirmación**: P7 Evaluar en dos etapas y justificar: una proposición se evalúa recorriendo el grafo y por álgebra booleana sobre matrices por contexto; toda respuesta puede trazarse hasta su justificación.
- **Cita**: «Toda respuesta puede trazarse hasta su justificación.» (`docs/v2/14-juego-del-lenguaje.md:118-119`)
- **Quién lo dice**: dueño (atribución).
- **Fecha**: 2026-10-08.
- **Tipo**: principio candidato (G, Etapa C, no implementado).
- **Razón dada**: ninguna.

**K-072**
- **Afirmación**: P8 Anchors de evaluación: un anchor puede ser una referencia textual o una evaluación «en código» o «en prompt» sobre el texto; la estructura de interés es una abstracción sobre el AST, no el AST crudo.
- **Cita**: «Un anchor puede ser una referencia textual, o una evaluación "en código" o "en prompt" sobre el texto… la estructura de interés es una **abstracción sobre el AST**, no el AST crudo.» (`docs/v2/14-juego-del-lenguaje.md:120-123`)
- **Quién lo dice**: dueño (atribución).
- **Fecha**: 2026-10-08.
- **Tipo**: principio candidato; el anchor de evaluación está «No implementado» (l.351).
- **Razón dada**: ninguna.

**K-073**
- **Afirmación**: P10 Modelo = tipo de subgrafo estable: la noción de modelo deja de ser una plantilla dura única y se separa en modelos de anclaje y de generación, clases con herencia y selectores estables sobre el AST.
- **Cita**: «pasa a separarse en modelos de **anclaje** y de **generación** como clases con herencia y selectores estructuralmente estables sobre el AST» (`docs/v2/14-juego-del-lenguaje.md:129-131`)
- **Quién lo dice**: dueño (atribución).
- **Fecha**: 2026-10-08.
- **Tipo**: principio candidato / decisión.
- **Razón dada**: ninguna aquí; ver K-088 (§18.7).

**K-074**
- **Afirmación**: P11 No todo es igual de indexable: lo menos estructurado se indexa pero cuesta más; los embeddings dan ubicación continua, útil a escala; co-ocurrencia ≠ `(R A B)`.
- **Cita**: «**co-ocurrencia ≠ `(R A B)`**» (`docs/v2/14-juego-del-lenguaje.md:134-135`)
- **Quién lo dice**: dueño (atribución).
- **Fecha**: 2026-10-08.
- **Tipo**: principio candidato.
- **Razón dada**: ninguna.

**K-075**
- **Afirmación**: P12 Tierra firme: primero la capa S funcionando bien; después una arquitectura sostenible; al final completar; se aprovecha lo existente y probado.
- **Cita**: «Primero la capa S funcionando bien; después una arquitectura sostenible; al final completar. Se aprovecha lo que existe y está probado» (`docs/v2/14-juego-del-lenguaje.md:136-138`)
- **Quién lo dice**: dueño (atribución). En la bitácora: «Dos principios más… tierra firme: primero la capa S» (`sesion-2026-10-08-09.md:38-40`).
- **Fecha**: 2026-10-08.
- **Tipo**: principio candidato (de método).
- **Razón dada**: ninguna.

**K-076**
- **Afirmación**: P13 Un Merkle por transversal: además de los árboles de cada documento, hay árboles transversales de dominio; su root hash delimita el recálculo por dominio.
- **Cita**: «"¿cambió algo aquí?" es comparar una raíz sin recalcular todo el store.» (`docs/v2/14-juego-del-lenguaje.md:143-144`)
- **Quién lo dice**: dueño (atribución).
- **Fecha**: 2026-10-08.
- **Tipo**: principio candidato / mecanismo.
- **Razón dada**: acotar el recálculo (misma cita).

**K-077**
- **Afirmación**: P14 Hechos comprimidos en vocabulario interpretable: la huella canónica se calcula siempre sobre los ids canónicos, nunca sobre la forma comprimida (identidad ≠ almacenamiento).
- **Cita**: «La huella canónica se calcula siempre sobre los ids canónicos, nunca sobre la forma comprimida (`identidad ≠ almacenamiento`).» (`docs/v2/14-juego-del-lenguaje.md:148-149`)
- **Quién lo dice**: dueño (atribución).
- **Fecha**: 2026-10-08.
- **Tipo**: principio candidato.
- **Razón dada**: ninguna.

**K-078**
- **Afirmación**: P15: todo hecho se mapea a `(R A B)` y su embedding se calcula sobre una verbalización determinista con modelo multilingüe, sin idioma fijo ni plantilla declarada.
- **Cita**: «sin idioma fijo ni plantilla declarada, mediante un modelo **multilingüe** (decisión 38: que `dog`, `perro` y `hund` caigan en la misma vecindad es un test exigido al modelo, no algo fijado por kimun)» (`docs/v2/14-juego-del-lenguaje.md:153-156`)
- **Quién lo dice**: dueño (atribución); `§17` registra que el dueño en `Q13` «rechaza el default» (l.845-846).
- **Fecha**: 2026-10-08.
- **Tipo**: decisión / mecanismo.
- **Razón dada**: ninguna.

### D. `14-juego-del-lenguaje.md`: capas, autoridad, clases, trackeado

**K-079**
- **Afirmación**: kimun se separa en tres capas con reglas distintas (caché, store estable, grafo), «para no convertir el store en un zapato chino».
- **Cita**: «Principio del dueño. Kimun se separa en **tres capas** con reglas distintas, para no convertir el store en un zapato chino» (`docs/v2/14-juego-del-lenguaje.md:185-186`)
- **Quién lo dice**: dueño (atribución del documento; «zapato chino» es giro del dueño según la sesión, no cita literal).
- **Fecha**: 2026-10-09.
- **Tipo**: principio candidato.
- **Razón dada**: «para no convertir el store en un zapato chino». La bitácora añade: «500 documentos de 1 KB no deberían dar un store de 500 KB; el store guarda punteros» (`sesion-2026-10-08-09.md:28-29`, pregunta del dueño parafraseada).

**K-080**
- **Afirmación**: caché = derivado, se recalcula desde fuente + contrato y se puede borrar sin perder conocimiento; store estable = hashes y anchors del ambiente, no guarda el contenido; grafo = el conocimiento, se ancla al ambiente por las huellas del store estable.
- **Cita**: «**derivado**: se recalcula desde fuente + contrato y se puede borrar sin perder conocimiento» (l.190); «**no guarda el contenido**: detecta cualquier modificación del ambiente por huella y permite **reconciliar**» (l.191); «**es el conocimiento**; se ancla al ambiente a través de las huellas del store estable» (l.192) (`docs/v2/14-juego-del-lenguaje.md:188-192`)
- **Quién lo dice**: dueño (atribución, resumido).
- **Fecha**: 2026-10-09.
- **Tipo**: principio candidato.
- **Razón dada**: ver K-081.

**K-081**
- **Afirmación**: regla normativa: los hashes existen para detectar mutaciones sin guardar el contenido; no se guarda copia verbatim «por si acaso»; el límite del borrado del caché exige registrar el contrato de parse/selector.
- **Cita**: «Los hashes existen para **detectar mutaciones sin guardar el contenido**. Si el ambiente cambió, el store lo sabe y reconcilia; no se guarda una copia verbatim "por si acaso".» (`docs/v2/14-juego-del-lenguaje.md:198-200`)
- **Quién lo dice**: dueño (atribución del §19); la nota entre paréntesis sobre `F08`/`K6` es del equipo (l.200-201).
- **Fecha**: 2026-10-09.
- **Tipo**: principio candidato.
- **Razón dada**: «para distinguir cambio de fuente de cambio de parser o gramática» (l.201, para registrar el contrato de parse).

**K-082**
- **Afirmación**: el grafo es un paquete aparte de la base; la base (store estable + caché) no depende de modelos ni de G; el grafo depende de la base.
- **Cita**: «La base (`store estable + caché`) no depende de modelos ni de G; el grafo depende de la base (decisión 43).» (`docs/v2/14-juego-del-lenguaje.md:202-203`)
- **Quién lo dice**: equipo (decisión 43); sin atribución al dueño. Duda del extractor: el código actual no lo cumple del todo (`P1-linea`, `preguntas-abiertas.md:79`).
- **Fecha**: 2026-10-09.
- **Tipo**: decisión.
- **Razón dada**: ninguna.

**K-083**
- **Afirmación**: la autoridad se parte por clase: bytes → el archivo (git su historia); estructura → pool/caché verificable por determinismo bajo contrato de parse; hechos → paquete del grafo más documentos `source` de decisiones humanas.
- **Cita**: «La autoridad **se parte por clase**; ya no hay una sola fuente de verdad (revisa `01 §4.1`; decisión 21).» (`docs/v2/14-juego-del-lenguaje.md:207`)
- **Quién lo dice**: equipo (decisión 21, 2026-10-08).
- **Fecha**: 2026-10-08.
- **Tipo**: decisión.
- **Razón dada**: ninguna directa; ver K-084.

**K-084**
- **Afirmación**: canónico ≠ persistido: un parse determinista es canónico y reconstruible; no hay que guardarlo completo, hay que poder verificarlo.
- **Cita**: «**canónico ≠ persistido.** Un parse determinista es canónico *y* reconstruible; no hay que guardarlo completo en el CAS, hay que poder verificarlo.» (`docs/v2/14-juego-del-lenguaje.md:217-218`)
- **Quién lo dice**: equipo.
- **Fecha**: 2026-10-08/09.
- **Tipo**: principio candidato.
- **Razón dada**: ninguna.

**K-085**
- **Afirmación**: §18 punto 1-2: todo documento es instancia de una clase, no hay documentos sin clase; lo que no calza se resuelve por herencia, no forzando el árbol.
- **Cita**: «**Todo documento es instancia de una clase.** No hay documentos sin clase.» (l.231) y «**Lo que no calza se resuelve por herencia**, no forzando el árbol» (l.240) (`docs/v2/14-juego-del-lenguaje.md:231,240`)
- **Quién lo dice**: dueño (atribución: «Principio del dueño (decisiones 41–42)», l.227). El dueño dijo luego, textual: «Pongámosle contexto, namespace, clase, tipo, etc. da lo mismo.» (`sesion-2026-11-15.md:173-175`).
- **Fecha**: 2026-10-08.
- **Tipo**: principio candidato.
- **Razón dada**: ninguna aquí; en `07`/`16`: no «archivos metidos enteros "en un zapato chino"» (`16:23-25`).

**K-086**
- **Afirmación**: §18.3: una clase cambiada es otra clase; las clases son inmutables; el documento se lee bajo el contrato con el que se escribió; no hay «texto viejo» que recuperar.
- **Cita**: «**Una clase cambiada es otra clase.** Las clases son inmutables: la clase con que se clasificó un documento sigue existiendo, y el documento sigue siendo instancia suya hasta que se reclasifique explícitamente.» (`docs/v2/14-juego-del-lenguaje.md:243-245`)
- **Quién lo dice**: dueño (atribución, §18).
- **Fecha**: 2026-10-08.
- **Tipo**: principio candidato.
- **Razón dada**: «No hay "texto viejo" que recuperar: el documento se lee bajo el contrato con el que se escribió.» (l.245-246)

**K-087**
- **Afirmación**: §18.4: no todo el texto se indexa; indexar es elegir qué de la estructura es conocimiento; lo inferible de modelo + contexto se queda en el archivo.
- **Cita**: «**No todo el texto se indexa.** Lo que se infiere de *modelo + contexto*… se queda en el archivo y **no entra al store**. Indexar es elegir qué de la estructura es conocimiento; no es meter el árbol entero en un zapato chino.» (`docs/v2/14-juego-del-lenguaje.md:248-251`)
- **Quién lo dice**: dueño (atribución, §18). El dueño textual: «NO todo el documento fuente necesita ser ingestado por kimun» (`sesion-2026-11-15.md:65-66`).
- **Fecha**: 2026-10-08 / 2026-11-15.
- **Tipo**: principio candidato.
- **Razón dada**: «no es meter el árbol entero en un zapato chino».

**K-088**
- **Afirmación**: §18.7: el modelo de anclaje (lectura: ancla lo que es conocimiento; lo no seleccionado no entra al store) y el de generación (escritura) son distintos; el round-trip estricto de v1 deja de ser obligación.
- **Cita**: «El template de v1 hacía las dos cosas a la vez (extraer y renderizar); en kimun se separan» (l.260-261); «El round-trip estricto de v1 (extraer y renderizar idéntico) deja de ser obligación: era consecuencia de usar un solo template para las dos direcciones.» (l.267-268) (`docs/v2/14-juego-del-lenguaje.md:260-268`)
- **Quién lo dice**: dueño (atribución, §18).
- **Fecha**: 2026-10-08.
- **Tipo**: decisión.
- **Razón dada**: «era consecuencia de usar un solo template para las dos direcciones».

**K-089**
- **Afirmación**: §18.8: el azúcar se observa en el nodo, no se declara: un nodo es azúcar en anclaje porque no hay nada anclado a él, y en generación porque es fórmula sobre el AST o string fijo.
- **Cita**: «**El azúcar se observa en el nodo, no se declara.**» (`docs/v2/14-juego-del-lenguaje.md:269`)
- **Quién lo dice**: dueño (atribución, §18); la nota abierta sobre `D0` (l.272-275) es del equipo.
- **Fecha**: 2026-10-08.
- **Tipo**: principio candidato.
- **Razón dada**: «No hace falta marcar documentos ni subclases para "ignorar" un párrafo» (l.272).

**K-090**
- **Afirmación**: §18.9: documentos `source` (el archivo es la verdad; el store guarda su anchor) y `generado` (la verdad son los datos de la instancia más su modelo; el archivo es proyección regenerable); la autoridad depende de la dirección.
- **Cita**: «**source (anclado):** el archivo es la verdad» (l.277); «**generado:** la verdad son los **datos de la instancia**… el archivo es una proyección regenerable» (l.279-280) (`docs/v2/14-juego-del-lenguaje.md:276-281`)
- **Quién lo dice**: dueño (atribución, §18); corregido por hallazgo `F10` y retiro de modelos del desk (l.281). El dueño textual posterior dijo que lo generado son «MATERIALIZACIONES DESDE MODELOS» (K-123).
- **Fecha**: 2026-10-08, corregido 2026-10-09.
- **Tipo**: decisión (parcialmente reemplazada).
- **Razón dada**: «no existe evidencia de instancia independiente fuera de los `.md` en el desk actual» (l.281, para la corrección).

**K-091**
- **Afirmación**: §20: trackeable es la colección de todos los anchors posibles; trackeado es lo que alimenta el grafo; el Merkle del store estable es sobre lo trackeado, para reconciliar localmente.
- **Cita**: «**Trackeable** es la colección de todos los anchors posibles… **Trackeado** es lo que alimenta el grafo de la KB: la proyección que indexa el modelo de anclaje.» (`docs/v2/14-juego-del-lenguaje.md:310-312`); «Si cambia algo trackeado, la huella sube hasta la raíz y se puede bajar solo por la rama que cambió, para **reconciliar localmente** sin recalcular el resto.» (l.313-315)
- **Quién lo dice**: dueño (atribución: «Principio del dueño (decisión 44)», l.307). Parte «a nivel de archivo» difería: `README.md` v2 l.88-92 y sesión l.198-200 (rehacer git diferido).
- **Fecha**: 2026-10-09.
- **Tipo**: principio candidato / mecanismo (el Merkle por ruta). Ver C-05.
- **Razón dada**: «para reconciliar localmente sin recalcular el resto».

**K-092**
- **Afirmación**: §7 reglas: recalcular tiene granularidad de hoja/nodo anclado; un anclaje perdido pasa a reconciliación y nunca se descarta ni se sobrescribe en silencio.
- **Cita**: «Un anclaje perdido pasa a reconciliación (`orphan` → `drifted`), **nunca se descarta ni se sobreescribe en silencio**.» (`docs/v2/14-juego-del-lenguaje.md:357-358`)
- **Quién lo dice**: equipo.
- **Fecha**: 2026-10-08/09.
- **Tipo**: principio candidato.
- **Razón dada**: ninguna.

**K-093**
- **Afirmación**: ni métricas estadísticas ni salidas de LLM deciden verdad automáticamente; ninguna afirmación pasa a verdad verificada en silencio; «el LLM no inventa: archiva».
- **Cita**: «ni métricas estadísticas ni salidas de LLM deciden verdad automáticamente, y ninguna afirmación pasa a verdad verificada en silencio sin trazabilidad» (`docs/v2/14-juego-del-lenguaje.md:607-609`)
- **Quién lo dice**: equipo («Principio firme compartido (en revisión `D-G` sin ambigüedad)»). Duda del extractor: se apoya en la corrección 2 del dueño (resumida en `capa-g-dudas.md:15-18`).
- **Fecha**: 2026-11-14/15.
- **Tipo**: principio candidato.
- **Razón dada**: ninguna.

**K-094**
- **Afirmación**: dirección vigente del dueño (D-G): sentido (`sinnvoll/sinnlos/unsinnig`) separado de verdad/soporte; no existe la categoría ontológica «propuesto».
- **Cita**: «**No existe la categoría ontológica «propuesto»** en el modelo de verdad del dueño.» (`docs/v2/14-juego-del-lenguaje.md:597`)
- **Quién lo dice**: dueño (resumido por el documento). Ver `capa-g-dudas.md:11-14` y `sesion-2026-10-08-09.md:98-100`.
- **Fecha**: 2026-10-08 (corrección); 2026-11-14.
- **Tipo**: decisión (con D-G abierta para el eje exacto).
- **Razón dada**: ninguna aquí.

**K-095**
- **Afirmación**: un conflicto lógico vive fuera del pool afirmado hasta que un actor lo resuelve; uno sin resolver no corrompe ni bloquea el resto; las consultas devuelven estado ambiguo con candidatos, nunca eligen arbitrariamente.
- **Cita**: «Un conflicto sin resolver no corrompe ni bloquea el resto de la KB: marca el `W_i` afectado y las consultas que lo tocan devuelven estado ambiguo con candidatos, nunca eligen arbitrariamente.» (`docs/v2/14-juego-del-lenguaje.md:624-625`)
- **Quién lo dice**: equipo (contrato objetivo, no implementado).
- **Fecha**: 2026-10-08.
- **Tipo**: decisión (contrato objetivo).
- **Razón dada**: ninguna.

**K-096**
- **Afirmación**: los índices derivados de G (matrices booleanas, índice Datalog) son derivados, nunca nodos del pool; nada de lo que produce una consulta se persiste salvo afirmación explícita por transacción.
- **Cita**: «Son **índices derivados**, nunca nodos del pool» (l.641-642); «Nada de lo que produce una consulta se persiste salvo afirmación explícita por transacción.» (l.649) (`docs/v2/14-juego-del-lenguaje.md:641-649`)
- **Quién lo dice**: equipo.
- **Fecha**: 2026-10-08.
- **Tipo**: principio candidato / mecanismo.
- **Razón dada**: ninguna.

**K-097**
- **Afirmación**: decisión 35: «Cualquiera propone (selector, motor, LLM); el humano tiene la autoridad máxima».
- **Cita**: «Cualquiera propone (selector, motor, LLM); el humano tiene la autoridad máxima» (`docs/v2/14-juego-del-lenguaje.md:691`)
- **Quién lo dice**: dueño (respuesta `Q3 el humano decide`, `14:842`), resumida. Estado: «Principio vigente / Contrato objetivo (UI pendiente)».
- **Fecha**: 2026-10-08.
- **Tipo**: decisión. Ver C-07 (tensión con «Kimun no es un store de lo que dice un humano»).
- **Razón dada**: ninguna.

**K-098**
- **Afirmación**: un motor es cualquier proceso que cumpla el contrato; kimun coordina la sensorización, persistencia, indexación y consulta; Matrix/wittgenstein es productor y evaluador, no almacén.
- **Cita**: «Un motor es cualquier proceso que cumpla el contrato; kimun coordina la sensorización, persistencia, indexación y consulta» (`docs/v2/14-juego-del-lenguaje.md:655-656`)
- **Quién lo dice**: equipo.
- **Fecha**: 2026-10-08, actualizado 2026-11-15.
- **Tipo**: decisión.
- **Razón dada**: ninguna.

### E. `14 §21` (identidad) y `fuentes-identidad.md`

**K-099**
- **Afirmación**: separa cuatro funciones: ID del nodo, contenido, hash (Merkle) y embedding.
- **Cita**: «Distinción base confirmada (separa cuatro funciones que el diseño content-addressed puro mezclaba)» (`docs/v2/14-juego-del-lenguaje.md:391`); hash: «**sensorizar el ambiente**: comprobar si lo marcado cambió respecto de la huella registrada» (l.397)
- **Quién lo dice**: dueño (resumido: «confirmada»).
- **Fecha**: 2026-11-14/15.
- **Tipo**: decisión.
- **Razón dada**: ID: «identificar las topologías marcadas y seguir su continuidad en el tiempo con niveles de abstracción; soportar vínculos» (l.395).

**K-100**
- **Afirmación**: §21 «zanjado por el dueño» 1: la identidad del nodo no es el hash ni su anclaje estructural; el hash Merkle es solo el mecanismo de sensorización.
- **Cita**: «El hash Merkle es únicamente el mecanismo de **sensorización**: comprueba vigencia del anchor y deja de sostener la afirmación cuando ocurre una mutación, sin constituir la identidad del nodo.» (`docs/v2/14-juego-del-lenguaje.md:404-405`)
- **Quién lo dice**: dueño (resumido por el documento).
- **Fecha**: 2026-10-09 y 2026-11-14.
- **Tipo**: decisión.
- **Razón dada**: ninguna.

**K-101**
- **Afirmación**: transparencia ante ruptura de anchor estructural: un anchor que se rompe es un borrado o una mutación; si es borrado no se conserva falsamente un anclaje y se declara que el soporte se rompió; si es mutación, el hash la detecta.
- **Cita**: «Un anchor estructural que se rompe es **un borrado o una mutación**. Si es borrado, no se conserva falsamente un anclaje que ya no apunta a nada… pero se **declara** con transparencia que su soporte estructural se rompió.» (`docs/v2/14-juego-del-lenguaje.md:419-423`)
- **Quién lo dice**: dueño (resumido; su cita original con comillas está en `fuentes-identidad.md:115-120`, ver K-105).
- **Fecha**: 2026-10-09.
- **Tipo**: principio candidato.
- **Razón dada**: ver K-105.

**K-102**
- **Afirmación**: la unidad no es una unidad autopoiética; en ella convergen varias dimensiones y permite recursión.
- **Cita**: «**La unidad es un nodo con identidad propia, no una unidad autopoiética:** en la unidad convergen varias dimensiones» (`docs/v2/14-juego-del-lenguaje.md:410-411`)
- **Quién lo dice**: dueño (resumido; repite K-054 y K-056).
- **Fecha**: 2026-11-14.
- **Tipo**: decisión (duplicada con K-054/K-056; se deja como cita de §21 para trazabilidad).
- **Razón dada**: ninguna.

**K-103**
- **Afirmación**: lo fijado por el dueño el 2026-10-09 (citado con comillas): identidad en sentido semántico, no hash; el hash es un resumen que permite verificar identidad pero no tiene significado.
- **Cita**: «La identidad de un nodo es su contenido, pero en el sentido **semántico**, NO en el sentido hash. El hash es una especie de resumen matemático que permite verificar identidad, pero no tiene ningún significado.» (`docs/v2/drafts/fuentes-identidad.md:109-111`)
- **Quién lo dice**: dueño (cita entre comillas del documento, no «»; el documento no da la fuente de la conversación). Duda del extractor: tomar como textual con la salvedad de que la sesión 2026-11-14 la corrigió («dejemos de hablar de identidad», K-129).
- **Fecha**: 2026-10-09.
- **Tipo**: principio candidato (revisado).
- **Razón dada**: «no tiene ningún significado» (el hash).

**K-104**
- **Afirmación**: dueño (comillas, 2026-10-09): los IDs deberían ser una organización taxonómica semántica por un lado y estructural por el otro (S estructural; M y G semántica).
- **Cita**: «Los IDs deberían ser una organización taxonómica **semántica** por un lado y **estructural** por el otro.» (`docs/v2/drafts/fuentes-identidad.md:112-114`)
- **Quién lo dice**: dueño (comillas). Sustituida por la corrección del 2026-11-14 («identidad = lugar» retirada, `14:9-10`).
- **Fecha**: 2026-10-09.
- **Tipo**: decisión reemplazada.
- **Razón dada**: ninguna.

**K-105**
- **Afirmación**: dueño (comillas, 2026-10-09): los IDs estructurales cumplen la función de anclaje hacia afuera, en ingesta o en proyección «(que al fin son lo mismo)»; si se rompe uno que soporta un claim, se declara.
- **Cita**: «Los IDs estructurales cumplen la función de **anclaje** de contenido semántico hacia afuera, en ingesta o en proyección (que al fin son lo mismo)… Lo importante es la **transparencia**: si se borra un ID estructural que soporta un claim de conocimiento, se declara. Si es mutación, el hash la detecta.» (`docs/v2/drafts/fuentes-identidad.md:115-120`)
- **Quién lo dice**: dueño (comillas; el documento la presenta como «Lo que el dueño ya fijó»).
- **Fecha**: 2026-10-09.
- **Tipo**: principio candidato.
- **Razón dada**: «si es borrado, no tiene sentido mantener el nodo (no apunta a nada); el conocimiento podría perdurar, pero sería otro nodo en otra capa y depende de lo anclado» (l.116-118).

**K-106**
- **Afirmación**: dueño (resumido, 2026-10-09): un símbolo nuevo nace en el contexto del documento; subirlo de contexto o declararlo `equivalent` es curaduría.
- **Cita**: «Un símbolo nuevo nace en el contexto del documento; subirlo de contexto o declararlo `equivalent` es curaduría.» (`docs/v2/drafts/fuentes-identidad.md:121-122`)
- **Quién lo dice**: dueño (lista «Lo que el dueño ya fijó», en comillas no textuales: el punto 4 no usa comillas).
- **Fecha**: 2026-10-09.
- **Tipo**: principio candidato.
- **Razón dada**: ninguna.

**K-107**
- **Afirmación**: en Matrix, «el mismo hecho en dos fuentes son dos hechos» y la identidad entre contextos es curaduría, «nunca coincidencia de strings» (fuentes citadas, no el dueño).
- **Cita**: «Identidad entre contextos = proyección no vacía, propuesta por convergencia y confirmada por regla o curado; **nunca coincidencia de strings**.» (`docs/v2/drafts/fuentes-identidad.md:68-70`)
- **Quién lo dice**: fuente externa citada (F10, `matrix-shrdlu-spec/specs/convergence.md`); lo recoge kimun como apoyo. No es dueño. Duda del extractor: el conjunto de fuentes F1-F13 es del ecosistema `wittgenstein` (paper del dueño), no verificado aquí.
- **Fecha**: 2026-10-09.
- **Tipo**: principio candidato (fuente externa).
- **Razón dada**: ninguna.

**K-108**
- **Afirmación**: contrato D0 (concilio): realidad, unidad, anclaje y observación son cosas distintas; solo la unidad tiene identidad de nodo, nace al marcarla y no cambia.
- **Cita**: «**unidad** | el **hecho detectado**: que se marcó una topología y se la sigue | sí, propia; nace al marcarla y no cambia» (`docs/v2/14-juego-del-lenguaje.md:438`); «**anclaje** | la referencia vigente de la unidad a la realidad: localizador + contrato de lectura | no; la unidad tiene anclajes sucesivos» (l.439)
- **Quién lo dice**: concilio (l.430-432: «ninguna es texto del dueño»).
- **Fecha**: 2026-11-15.
- **Tipo**: decisión (contrato derivado).
- **Razón dada**: ninguna directa; deriva de K-054, K-058.

**K-109**
- **Afirmación**: contrato D0 reglas 1-3: una observación nueva no es una unidad nueva; mientras el anclaje resuelve, un cambio es una mutación de la unidad; la ausencia no termina una unidad (cerrar o re-anclar se declara con actor y evidencia).
- **Cita**: «**La ausencia no termina una unidad.** Cuando el anclaje deja de resolver, el sensor informa `missing` y la unidad sigue, sin anclaje vigente» (`docs/v2/14-juego-del-lenguaje.md:446-448`)
- **Quién lo dice**: concilio.
- **Fecha**: 2026-11-15.
- **Tipo**: decisión (contrato derivado).
- **Razón dada**: «un montaje que desaparece un instante no la mata» (l.448).

**K-110**
- **Afirmación**: contrato D0 regla 4: una unidad no se bifurca ni se funde; copiar, dividir y fusionar crean unidades nuevas con linaje declarado; dos marcas son dos unidades aunque lo leído sea idéntico.
- **Cita**: «**Una unidad no se bifurca ni se funde.** Copiar, dividir y fusionar crean unidades nuevas, unidas a las anteriores por linaje declarado. Dos marcas son dos unidades aunque lo leído sea idéntico» (`docs/v2/14-juego-del-lenguaje.md:450-452`)
- **Quién lo dice**: concilio.
- **Fecha**: 2026-11-15.
- **Tipo**: decisión (contrato derivado).
- **Razón dada**: «(resuelve la tensión de `§18.8`)» (l.452).

**K-111**
- **Afirmación**: contrato D0 reglas 5-6: el sensor no distingue editar de reemplazar (por defecto es mutación; el reemplazo se declara); el sensor propone, y el cierre, la continuidad y la proyección entre contextos se declaran.
- **Cita**: «**El sensor propone; el cierre, la continuidad y la proyección entre contextos se declaran.**» (`docs/v2/14-juego-del-lenguaje.md:457`)
- **Quién lo dice**: concilio.
- **Fecha**: 2026-11-15.
- **Tipo**: decisión (contrato derivado).
- **Razón dada**: ninguna.

**K-112**
- **Afirmación**: contrato D0 regla 7: el id es único en el store que lo acuña, nunca reutilizado, opaco al contenido, a la ruta y a la coordenada de una relación, y estable de por vida; direccionar valores por hash sigue siendo válido pero no puede servir de identidad.
- **Cita**: «**El id** es único en el store que lo acuña, nunca reutilizado, opaco al contenido, a la ruta y a la coordenada de una relación, y estable de por vida. Direccionar **valores** por hash sigue siendo válido; lo que no puede es servir de identidad de una unidad.» (`docs/v2/14-juego-del-lenguaje.md:458-460`)
- **Quién lo dice**: concilio.
- **Fecha**: 2026-11-15.
- **Tipo**: decisión (contrato derivado). Ver C-08 con el dueño: «dejemos de hablar de identidad».
- **Razón dada**: ninguna.

**K-113**
- **Afirmación**: K1c (inferencia del concilio/equipo): cada campo de primer nivel que selecciona el modelo de un documento tipado es una unidad con id propio (ULID acuñado la primera vez), persistido en el descriptor del árbol: «es store, no caché».
- **Cita**: «ULID acuñado la primera vez que el campo se registra, persistido en el descriptor del árbol como `:units {campo id}`: es store, no caché» (`docs/v2/14-juego-del-lenguaje.md:471-473`); «Las decisiones de K1c… son **inferencias del concilio/equipo**, no palabras del dueño.» (l.476-477)
- **Quién lo dice**: concilio/equipo (marca explícita).
- **Fecha**: 2026-11-15.
- **Tipo**: hecho de implementación.
- **Razón dada**: ninguna.

**K-114**
- **Afirmación**: K1e/K1f/K1h/S2b-r (inferencias del equipo): las unidades de sección, bloque, clave anidada, ítem y rango se marcan por declaración, el sensor propone candidatos y «kimun no decide continuidad».
- **Cita**: «**kimun no decide continuidad**: una escritura normal registra la huella nueva de una marca `mutated` y no toca las demás, y el cambio de anclaje o el cierre los declara un actor» (`docs/v2/14-juego-del-lenguaje.md:495-497`)
- **Quién lo dice**: equipo (marca «inferencia del equipo», l.490-491, 499-500).
- **Fecha**: 2026-11-15.
- **Tipo**: hecho de implementación / mecanismo.
- **Razón dada**: ninguna.

### F. Sesión con el dueño del 2026-11-15 y 2026-11-16 (`sesion-2026-11-15.md`)

Todas las citas de esta sección son literales del dueño (entre «»), salvo que se indique que es «Lectura» (equipo).

**K-115**
- **Afirmación**: una clase es un criterio para indexar según el tipo de documento (formato, función semántica, contenido); un nodo puede llevar varias clases a la vez, una por eje.
- **Cita**: «Un documento fuente tiene una clase según qué tipo de documento es… todo esto aparte de dónde está ubicado o de su dirección; ahí cada una de esas clases puede permitirnos crear un "template" donde podemos documentar semánticamente» (`docs/v2/drafts/sesion-2026-11-15.md:15-22`)
- **Quién lo dice**: dueño (textual). La confirmación «correcto» de varias clases por eje y nombres con puntos como jerarquía está resumida por el documento (l.35-36).
- **Fecha**: 2026-11-15.
- **Tipo**: decisión.
- **Razón dada**: la pregunta del equipo «salía solamente de no entender qué estamos haciendo» (l.13-14, resumen del documento).

**K-116**
- **Afirmación**: lo que hay hacia «la abstracción» son anchors que apuntan a nodos estructurales y, luego, nodos puros con contenido (fichas zettelkasten), que reproducen lo que hacen los modelos de SLDB.
- **Cita**: «lo que en realidad vamos a tener son indexaciones o anchors en un principio que van a apuntar hacia algún "nodo estructural" de documento o carpeta o sección. Luego tenemos los "nodos puros" que tienen contenido… Y en ese terreno es básicamente reproducir lo que hacen los modelos de SLDB.» (`docs/v2/drafts/sesion-2026-11-15.md:28-33`)
- **Quién lo dice**: dueño (textual).
- **Fecha**: 2026-11-15.
- **Tipo**: decisión.
- **Razón dada**: ninguna.

**K-117**
- **Afirmación**: kimun trata solo con cosas que son grafos; la homoiconicidad del lisp permite que kimun se indexe a sí mismo; el contenido real vive en los documentos y las abstracciones de kimun en formato grafo; ver el conocimiento exige materializarlo en otro lado.
- **Cita**: «kimun trata solo con cosas que son "grafos", y ahí entra la gracia de usar un flavour de lisp en vez de otra cosa, la homoiconicidad… El contenido real vive en los documentos, pero las "abstracciones" que hace kimun viven en formato grafo. Para poder "ver el conocimiento" hay que materializarlo en otro lado» (`docs/v2/drafts/sesion-2026-11-15.md:44-49`)
- **Quién lo dice**: dueño (textual).
- **Fecha**: 2026-11-15.
- **Tipo**: principio candidato.
- **Razón dada**: «la gracia de usar un flavour de lisp en vez de otra cosa, la homoiconicidad».

**K-118**
- **Afirmación**: una ficha puede existir sin ancla; lo importante no es el nodo, son sus relaciones.
- **Cita**: «Sí puede existir una ficha sin ancla a nada, pero recuerda, lo importante no es el nodo mismo, son sus relaciones.» (`docs/v2/drafts/sesion-2026-11-15.md:51-52`)
- **Quién lo dice**: dueño (textual).
- **Fecha**: 2026-11-15.
- **Tipo**: principio candidato.
- **Razón dada**: ninguna.

**K-119**
- **Afirmación**: kimun solo ve, sintetiza y genera, y no debería exigir nada al resto.
- **Cita**: «Kimun solo ve, sintetiza y genera, no debería exigir nada al resto.» (`docs/v2/drafts/sesion-2026-11-15.md:54`)
- **Quién lo dice**: dueño (textual). Citado también en `README.md:13-14` y `05-estado.md` decisión 48 (l.142).
- **Fecha**: 2026-11-15.
- **Tipo**: principio candidato (definición de qué es kimun).
- **Razón dada**: ninguna.

**K-120**
- **Afirmación**: componentes con fronteras bien marcadas en código: mecanismo de marcado, descomposición (tree-sitter), generación de archivos, nodos, relaciones (que son nodos) y modelos de conocimiento; no todo el documento fuente necesita ser ingestado.
- **Cita**: «Una parte es el mecanismo de marcado, otra es la de "descomposición" de cosas en grafos… (y ahí es muy importante tener en cuenta que NO todo el documento fuente necesita ser ingestado por kimun), otra más es la generación de archivos, otra son los nodos, otra son las relaciones (que a su vez son nodos dentro de kimun) y muy importante; otra son los "modelos de conocimiento" que tenemos.» (`docs/v2/drafts/sesion-2026-11-15.md:62-68`)
- **Quién lo dice**: dueño (textual).
- **Fecha**: 2026-11-15.
- **Tipo**: principio candidato (partición de componentes).
- **Razón dada**: ninguna.

**K-121**
- **Afirmación**: lo que traza las fronteras es clean_code, no duplicar fronteras; un grafo difícil de leer es un grafo donde las fronteras están mal puestas.
- **Cita**: «Creo que lo que traza las fronteras al final es clean_code, NO duplicar fronteras y buenas prácticas de desarrollo finalmente. Un grafo difícil de leer es un grafo donde las fronteras están mal puestas.» (`docs/v2/drafts/sesion-2026-11-15.md:72-75`)
- **Quién lo dice**: dueño (textual).
- **Fecha**: 2026-11-15.
- **Tipo**: principio candidato (de método).
- **Razón dada**: «un grafo difícil de leer es un grafo donde las fronteras están mal puestas».

**K-122**
- **Afirmación**: en kimun los átomos pasan a ser fichas indexadas en los documentos de spec, sin duplicidad de fuentes; el merkle_tree detecta cualquier variación en esos documentos.
- **Cita**: «la idea es que en kimun los átomos pasen a ser fichas que a su vez están indexadas en los documentos de spec, entonces ya no tenemos duplicidad de fuentes, tenemos una cadena donde hay conocimiento en el grafo que sabemos que está en concordancia con lo que dicen los SPEC gracias al merkle_tree que debería detectar cualquier variación en esos documentos.» (`docs/v2/drafts/sesion-2026-11-15.md:84-88`)
- **Quién lo dice**: dueño (textual).
- **Fecha**: 2026-11-15.
- **Tipo**: principio candidato.
- **Razón dada**: «ya no tenemos duplicidad de fuentes» y concordancia verificable por merkle_tree.

**K-123**
- **Afirmación**: todos los documentos que genera SLDB pasan a ser materializaciones desde modelos; los documentos fuente son los de cualquier otro proyecto, como si no usara nada de kimun/sldb/deskops.
- **Cita**: «TODOS los documentos que genera SLDB siguen lo mismo. Pasarían a ser MATERIALIZACIONES DESDE MODELOS. Los documentos fuentes son los documentos fuentes de cualquier otro proyecto tal y como si no usara NADA de kimun/sldb/deskops.» (`docs/v2/drafts/sesion-2026-11-15.md:90-92`)
- **Quién lo dice**: dueño (textual).
- **Fecha**: 2026-11-15.
- **Tipo**: decisión.
- **Razón dada**: ninguna.

**K-124**
- **Afirmación**: nada se borra automáticamente; lo que nada referencia se marca «borrado» y la limpieza se quita después, según política declarada por proyecto y por tipo de dato.
- **Cita**: «no deberíamos borrar nada así automáticamente, algo que nada referencia se marca como "borrado" y luego si queremos por ejemplo reducir el caché o limpiar se quita.» (`docs/v2/drafts/sesion-2026-11-15.md:101-103`); «eso debería poder declararse por cada proyecto y según cada tipo de dato.» (l.105)
- **Quién lo dice**: dueño (textual). «Supuesto del equipo, sin confirmar: sin política declarada no se quita nada» (l.108-109).
- **Fecha**: 2026-11-15.
- **Tipo**: decisión.
- **Razón dada**: ninguna explícita; su pregunta inicial es «entiendo que clojure es inmutable o no?» (l.101).

**K-125**
- **Afirmación**: las declaraciones deben vivir como formas de Clojure en archivos con docstring tipado; el store solo es un índice derivado y reconstruible; el journal y los planes como registro propio dejan de hacer falta.
- **Cita**: «Creo que es un poco redundante tener ese comando de journal o no?… No será simplemente cosa de usar docstrings tipados dentro del código mismo?» (`docs/v2/drafts/sesion-2026-11-15.md:114-116`); respuesta: «Así es.» (l.121)
- **Quién lo dice**: dueño (textual; la pregunta que contesta «Así es.» es del equipo, l.118-120).
- **Fecha**: 2026-11-15.
- **Tipo**: decisión (el equipo anota: «no está diseñado», l.127-128).
- **Razón dada**: redundancia («Me cuesta un poco entender esto el journal y los planes como algo distinto a simplemente escribir código en clojure», l.114-115).

**K-126**
- **Afirmación**: el dueño rechazó un diseño escrito por un agente: «Hardcodeó cosas que dijimos pero no entiende bien las ideas arquitectónicas ni la filosofía del proyecto».
- **Cita**: «Creo que lo que propuso el agente está mal planteado. Hardcodeó cosas que dijimos pero no entiende bien las ideas arquitectónicas ni la filosofía del proyecto.» (`docs/v2/drafts/sesion-2026-11-15.md:166-167`)
- **Quién lo dice**: dueño (textual).
- **Fecha**: 2026-11-15.
- **Tipo**: hecho de proceso (relevante para cómo se derivan principios: de la filosofía, no de lo hardcodeado). Duda del extractor: es una advertencia sobre el método, no un principio de sldb.
- **Razón dada**: «no entiende bien las ideas arquitectónicas ni la filosofía del proyecto».

**K-127**
- **Afirmación**: contexto, namespace, clase, tipo son formas de marcar nodos (taggear) que permiten hacer relaciones; da lo mismo cómo se llamen.
- **Cita**: «Lo importante es que tenemos muchas formas de marcar los nodos ("taggear") y que esas formas permiten hacer relaciones. Pongámosle contexto, namespace, clase, tipo, etc. da lo mismo.» (`docs/v2/drafts/sesion-2026-11-15.md:173-175`)
- **Quién lo dice**: dueño (textual).
- **Fecha**: 2026-11-15.
- **Tipo**: principio candidato.
- **Razón dada**: «esas formas permiten hacer relaciones».

**K-128**
- **Afirmación**: los archivos de declaración viven en el disco; kimun los puede indexar o no; lo indexado pasa a ser parte de la «topología» que se controla.
- **Cita**: «En el disco. Kimun los puede indexar o no, lo importante es que lo indexado pasa a ser parte de la "topología" que estamos controlando.» (`docs/v2/drafts/sesion-2026-11-15.md:176-178`)
- **Quién lo dice**: dueño (textual).
- **Fecha**: 2026-11-15.
- **Tipo**: decisión.
- **Razón dada**: ninguna.

**K-129**
- **Afirmación**: dos niveles de monitoreo: hasta el archivo (lo hace git) y dentro de los archivos, a nivel de fields; solo lo anclado importa a nivel de fields; hay que dejar de hablar de identidad porque confunde.
- **Cita**: «dejemos de hablar de identidad porque confunde. Mira, creo que tenemos 2 niveles. 1- es el monitoreo "hasta" el nivel de archivo, que es básicamente lo que hace git. 2- el monitoreo "dentro" de los archivos a nivel de fields. Solo lo que está anchored importa a nivel de fields.» (`docs/v2/drafts/sesion-2026-11-15.md:181-185`)
- **Quién lo dice**: dueño (textual).
- **Fecha**: 2026-11-15.
- **Tipo**: decisión.
- **Razón dada**: «La wea es que estamos teniendo un problema en la persistencia» (l.185-186).

**K-130**
- **Afirmación**: la realidad existe no en el sistema sino en el código de afuera; es «la regla más importante de este repo»; hay que aprovechar git para detectar mutaciones sobre lo que no se ha ingestado.
- **Cita**: «NO estamos aprovechando la regla más importante de este repo, la realidad existe NO en nuestro sistema, sino en el código de afuera.» (`docs/v2/drafts/sesion-2026-11-15.md:189-190`); «aprovechemos por ejemplo a git para detectar mutaciones sobre las que no tenemos conocimiento ingestado.» (l.192-193)
- **Quién lo dice**: dueño (textual).
- **Fecha**: 2026-11-15.
- **Tipo**: principio candidato (el dueño la llama «la regla más importante»).
- **Razón dada**: ninguna aparte de «problema en la persistencia».

**K-131**
- **Afirmación**: las clases permiten reutilizar código: indexar muchas cosas iguales es una declaración en lista; hay que aprovechar la homoiconicidad para comprimir las declaraciones que sí importan.
- **Cita**: «La gracia de poder hacer clases es que así podemos reutilizar código, lo que haría que indexar muchas cosas iguales sea una declaración en lista nomás… Estamos fallando en aprovechar la homoiconicidad para comprimir las declaraciones que SÍ importan.» (`docs/v2/drafts/sesion-2026-11-15.md:186-189`)
- **Quién lo dice**: dueño (textual).
- **Fecha**: 2026-11-15.
- **Tipo**: principio candidato.
- **Razón dada**: «lo que haría que indexar muchas cosas iguales sea una declaración en lista nomás».

**K-132**
- **Afirmación**: hay dos tipos de caché: el generado debe separarse entre código comprimido (piensa en git) y código explícito; confirmado por el dueño con «estás en lo correcto».
- **Cita**: «tenemos 2 tipos de cache» (l.191); «Y sí, estás en lo correcto.» (l.199) (`docs/v2/drafts/sesion-2026-11-15.md:187-199`)
- **Quién lo dice**: dueño (textual); la lectura «comprimido = para máquinas y desechable; explícito = lo que importa, expandido y legible» es del equipo (l.200).
- **Fecha**: 2026-11-15.
- **Tipo**: decisión.
- **Razón dada**: «cuando indexemos una base de código completa, en ese caso el "cache" generado TIENE que separarse entre código comprimido (piensa en git) y código explícito» (l.187-189).

**K-133**
- **Afirmación**: rehacer git y usar git son dos opciones; hay que hacer ambas porque responden cosas distintas, pero rehacer queda explícitamente diferido.
- **Cita**: «Creo que tenemos que hacer ambas porque responden cosas distintas, pero por ahora dejemos el rehacer para después.» (l.195-196); «el "rehacer git" déjalo EXPLÍCITAMENTE diferido para después.» (l.198) (`docs/v2/drafts/sesion-2026-11-15.md:195-198`)
- **Quién lo dice**: dueño (textual).
- **Fecha**: 2026-11-15.
- **Tipo**: decisión.
- **Razón dada**: «responden cosas distintas».

**K-134**
- **Afirmación**: paridad con v1 suspendida; borrar toda la grasa porque lo borrado vive en el historial git.
- **Cita**: «olvidémonos de la paridad con v1 hasta que terminemos esta "rearquitecturización" que estamos haciendo.» (`docs/v2/drafts/sesion-2026-11-15.md:143-144`); «necesito que borres toda la grasa, incluidos esos adaptadores. No tengas cuidado, todo lo que se borra vive en el historial git.» (l.154-155)
- **Quién lo dice**: dueño (textual).
- **Fecha**: 2026-11-15.
- **Tipo**: decisión.
- **Razón dada**: «todo lo que se borra vive en el historial git».

**K-135**
- **Afirmación**: tree-sitter debe poder armar el AST de todo; quitar el adaptador Python «no tiene sentido».
- **Cita**: «no entiendo por qué si estamos usando tree-sitter no podemos ver clojure, no puede tree-sitter armar el AST de todo?» (l.131-132); «Quita ese adaptador python, no tiene sentido.» (l.134) (`docs/v2/drafts/sesion-2026-11-15.md:131-134`)
- **Quién lo dice**: dueño (textual).
- **Fecha**: 2026-11-15.
- **Tipo**: decisión.
- **Razón dada**: «si estamos usando tree-sitter».

**K-136**
- **Afirmación**: criterio de «listo» del dueño: ser el núcleo nuevo de sldb y usar un proyecto avanzado como deskops e ingestarlo.
- **Cita**: «esto no está listo hasta que no sea capaz de 1- Ser el nucleo nuevo de sldb y 2- Usar algun proyecto ya avanzado como deskops y ingestarlo.» (`docs/v2/drafts/diseno-nucleo-sldb.md:21-22`; también `diseno-leer.md:8`)
- **Quién lo dice**: dueño (textual; fecha 2026-11-16 según `diseno-leer.md:8`).
- **Fecha**: 2026-11-16.
- **Tipo**: decisión (relación kimun-sldb).
- **Razón dada**: ninguna.

**K-137**
- **Afirmación**: «núcleo nuevo de sldb»: lo que se pueda implementar fácilmente se implementa en kimun; lo periférico puede ser adaptadores a Python o SDK.
- **Cita**: «No, puta, para todo lo que se pueda implementar facilmente, implementemoslo en kimun. Pero muy posiblemente haya cosas "perifericas" para las que sea mas facil hacer adaptadores a python o sdk» (`docs/v2/drafts/sesion-2026-11-15.md:224`)
- **Quién lo dice**: dueño (textual).
- **Fecha**: 2026-11-16.
- **Tipo**: decisión. El dueño no definió «fácil» ni «periférico» (l.228-229, texto del coordinador).
- **Razón dada**: ninguna.

**K-138**
- **Afirmación**: kgdb está integrado en sldb, no congelado aparte; el núcleo es el grafo con predicados y entender y migrar bien los modelos.
- **Cita**: «kgdb mas que congelado, está integrado en sldb. Creo que conocer eso te va a desbloquear lo de las reglas» (l.236-237); «bueno, eso y entender (y migrar bien) los modelos» (l.241) (`docs/v2/drafts/sesion-2026-11-15.md:236-241`)
- **Quién lo dice**: dueño (textual).
- **Fecha**: 2026-11-16.
- **Tipo**: decisión (descripción de sldb).
- **Razón dada**: «te va a desbloquear lo de las reglas».

**K-139**
- **Afirmación**: «En kimun tambien el documento es la fuente, para que crees que tenemo anchor?»
- **Cita**: «En kimun tambien el documento es la fuente, para que crees que tenemo anchor?» (`docs/v2/drafts/sesion-2026-11-15.md:245`)
- **Quién lo dice**: dueño (textual), corrigiendo al coordinador (l.243-244).
- **Fecha**: 2026-11-16.
- **Tipo**: principio candidato (definición de anchor y de fuente).
- **Razón dada**: «para que crees que tenemo anchor?» (los anchors existen para apuntar a la fuente).

**K-140**
- **Afirmación**: SLDB ya está publicado y «kimun» es un nombre que el dueño quiere reutilizar en otra cosa; el producto es SLDB y este repo construye su núcleo nuevo.
- **Cita**: «SLDB ya está publicado. Y kimun es un nombre que me gustaría reutilizar en otra cosa» (`docs/v2/drafts/sesion-2026-11-15.md:261`)
- **Quién lo dice**: dueño (textual); la lectura «lo que se construye… es su núcleo nuevo» es del coordinador (l.263-266), no del dueño.
- **Fecha**: 2026-11-16.
- **Tipo**: decisión (relación kimun-sldb). Ver C-06.
- **Razón dada**: ninguna.

**K-141**
- **Afirmación**: kimun reemplazará el núcleo de sldb; el wrapper Python se agrega después de que kimun esté probadamente funcionando.
- **Cita**: «**kimun reemplazará el núcleo de sldb, y el wrapper Python va después de la prueba** (dueño, 2026-11-15)» (`docs/v2/05-estado.md:141`)
- **Quién lo dice**: dueño (resumido por el documento, no citado textual); el criterio «probadamente funcionando» «es una propuesta del equipo… pendiente del dueño» (mismo l.141).
- **Fecha**: 2026-11-15.
- **Tipo**: decisión.
- **Razón dada**: ninguna.

### G. Otros documentos (sesión 10-08/09, capa G, README, `05`, `02`)

**K-142**
- **Afirmación**: la bitácora: el dueño pidió que no se volviera atrás del spec original: motor AST-first para tratar texto, código y otros archivos como conocimiento; conocimiento es grafo; Clojure por ser un lisp.
- **Cita**: «kimun es un motor AST-first para tratar texto, código y otros archivos como conocimiento; conocimiento es grafo (colección de proposiciones `(R A B)`); Clojure por ser un lisp.» (`docs/v2/drafts/sesion-2026-10-08-09.md:11-13`)
- **Quién lo dice**: dueño (parafraseado por la bitácora; «No es autoridad», l.3).
- **Fecha**: 2026-10-08.
- **Tipo**: decisión.
- **Razón dada**: «no volver atrás respecto del spec original de kimun».

**K-143**
- **Afirmación**: `AtomDoc` era un antipatrón: un atom es conocimiento y vive como nodos M/G del grafo; todo documento es instancia de una clase.
- **Cita**: «**`AtomDoc` era un antipatrón** (no había sistema de nodos claro): un atom es conocimiento, vive como nodos M/G del grafo.» (`docs/v2/drafts/sesion-2026-10-08-09.md:66-67`)
- **Quién lo dice**: bitácora (sin atribución clara; duda del extractor: puede ser del dueño o del equipo). Relevante para sldb porque `AtomDoc` es un modelo de deskops/sldb.
- **Fecha**: 2026-10-08/09.
- **Tipo**: decisión.
- **Razón dada**: «no había sistema de nodos claro».

**K-144**
- **Afirmación**: corrección del dueño (capa G): no existe la categoría «propuesto»; dos ejes, sentido (sinnvoll/sinnlos/unsinnig) y verdad (anclado o derivado).
- **Cita**: «**No existe la categoría "propuesto".**… **Sentido:** `sinnvoll`, `sinnlos`, `unsinnig`. **Verdad:** **anclado** (anchored) o **derivado**.» (`docs/v2/drafts/capa-g-dudas.md:11-14`)
- **Quién lo dice**: dueño («textuales en espíritu», l.9, es decir, no literal).
- **Fecha**: 2026-10-08.
- **Tipo**: decisión (con D-G abierta sobre si el eje es de verdad o de soporte, `00:43`).
- **Razón dada**: «Wittgenstein separa dos categorías distintas» (l.11).

**K-145**
- **Afirmación**: kimun no es un store de lo que dice un humano; es un aparato para, dado un conjunto de sources, dejar anclaje y formalizar conocimiento; más cercano a Lean.
- **Cita**: «**Kimun no es un store de lo que dice un humano.** Lo que dice un humano puede estar mal. Es un aparato para, dado un conjunto de *sources*… dejar **anclaje** y **formalizar** conocimiento. Más cercano a **Lean** que a una base de afirmaciones.» (`docs/v2/drafts/capa-g-dudas.md:15-18`)
- **Quién lo dice**: dueño («textuales en espíritu», no literal).
- **Fecha**: 2026-10-08.
- **Tipo**: principio candidato.
- **Razón dada**: «Lo que dice un humano puede estar mal.»

**K-146**
- **Afirmación**: por qué grafo: el conocimiento es un conjunto de hechos que se relacionan entre sí bajo un contexto; entre el símbolo `(R A B)` y el signo lingüístico hay drift.
- **Cita**: «el conocimiento es un conjunto de hechos que se relacionan entre sí **bajo un contexto**» (`docs/v2/drafts/capa-g-dudas.md:19-20`)
- **Quién lo dice**: dueño («textuales en espíritu»).
- **Fecha**: 2026-10-08.
- **Tipo**: principio candidato.
- **Razón dada**: «Principio base que ni las KB en grafo ni los LLMs consideran» (l.19).

**K-147**
- **Afirmación**: README raíz: kimun ve, sintetiza y genera; la realidad vive en las fuentes; hasta el archivo usa git y dentro del archivo vigila solo lo anclado; rehacer git está diferido.
- **Cita**: «Reality lives in the sources (documents, code), not in kimun. kimun asks nothing of them: it **sees** them… **synthesizes** a graph of propositions, and **generates** (materializes) documents and answers from that graph.» (`README.md:8-10`)
- **Quién lo dice**: equipo (README; la cita del dueño aparece aparte en l.13-14).
- **Fecha**: 2026-11-16.
- **Tipo**: principio candidato (reformulación de K-119 y K-130).
- **Razón dada**: ninguna.

**K-148**
- **Afirmación**: el estado real de kimun: se está rearquitecturando; no hay release; declaraciones en Clojure evaluadas con sci; la capa G espera D-G; no existen nodos de código ni relaciones como nodos ni generación desde proposiciones.
- **Cita**: «**kimun is being re-architected; there is no published release.**» (`README.md:18`)
- **Quién lo dice**: equipo.
- **Fecha**: 2026-11-16.
- **Tipo**: hecho de implementación.
- **Razón dada**: ninguna.

**K-149**
- **Afirmación**: tabla de autoridad de kimun: ante contradicción gana el número menor; los borradores de la dirección (punto 0) ganan sobre `01`, `14`, `02`...
- **Cita**: «De mayor a menor. Ante contradicción gana el número menor.» (`docs/v2/README.md:22`); «0. (borradores, pero lo vigente para la dirección) `drafts/sesion-2026-11-15.md`…» (l.24)
- **Quién lo dice**: equipo (README).
- **Fecha**: 2026-11-16.
- **Tipo**: decisión (regla de autoridad).
- **Razón dada**: ninguna. Ver C-02.

**K-150**
- **Afirmación**: lo diferido o reemplazado: `02 §5` y `10` (rehacer git) fueron diferidos por el dueño; `16` en lo de leer como fuentes los Markdown del desk con modelos regenerados quedó reemplazado.
- **Cita**: «describen mecanismos que **rehacen git**; el dueño los difirió explícitamente el 2026-11-15» (`docs/v2/README.md:88-90`)
- **Quién lo dice**: equipo (resumen de K-133).
- **Fecha**: 2026-11-16.
- **Tipo**: decisión.
- **Razón dada**: ninguna.

**K-151**
- **Afirmación**: decisión 19 (dueño, 2026-10-06): política de lenguajes: lógica de alto nivel mayormente en Clojure; admite servicios nativos y plugins en cualquier lenguaje si hay frontera clara (protocolo documentado), «nunca lógica de dominio repartida entre lenguajes».
- **Cita**: «pocos y con frontera clara — un protocolo documentado… nunca lógica de dominio repartida entre lenguajes» (`docs/v2/05-estado.md:113`)
- **Quién lo dice**: dueño (etiqueta «decisión del dueño (2026-10-06)», resumida).
- **Fecha**: 2026-10-06.
- **Tipo**: decisión.
- **Razón dada**: «para no reimplementar lo que ya existe» (l.113).

**K-152**
- **Afirmación**: decisión 12: «un solo producto v2: sldb v1 y kgdb se congelan (`v1-frozen`)»; decisión 17: tres nombres para tres cosas (kimun, pron, knowledge).
- **Cita**: «**un solo producto v2**: sldb v1 y kgdb se congelan (`v1-frozen`); la lectura del evaluador de `pron` se porta aquí» (`docs/v2/05-estado.md:106`)
- **Quién lo dice**: equipo (decisiones 1-47 sin autor; título de §3: «confirmadas por el usuario salvo las marcadas», l.91, sin cita).
- **Fecha**: 2026-09 (plan 2026-09-06).
- **Tipo**: decisión (superada por K-140: SLDB sigue publicado y es el producto; ver C-06).
- **Razón dada**: ninguna.

**K-153**
- **Afirmación**: invariantes del kernel implementado: «id(nodo) = hash(contenido canónico)» (inv. 2) y «Lo derivado se reconstruye desde log + pool; no tiene autoridad» (inv. 10).
- **Cita**: «2.  id(nodo) = hash(contenido canónico); mismo contenido ⇒ mismo id.» (`docs/v2/02-sustrato-computacional.md:856`)
- **Quién lo dice**: equipo (contrato del kernel); marcado superado como identidad objetivo en l.3-7 («Corrección del dueño, 2026-11-14»).
- **Fecha**: 2026-10 (contrato); 2026-11-14 (corrección).
- **Tipo**: hecho de implementación (reemplazado como objetivo).
- **Razón dada**: ninguna.

**K-154**
- **Afirmación**: en el kernel implementado, los ids de árbol son nominales (ULID acuñado al crear), no content-addressed, «un id por contenido sería absurdo porque cada edición lo cambiaría».
- **Cita**: «es el análogo de un *ref* de Git; un id por contenido sería absurdo porque cada edición lo cambiaría.» (`docs/v2/02-sustrato-computacional.md:155-156`)
- **Quién lo dice**: equipo.
- **Fecha**: 2026-10 (contrato).
- **Tipo**: mecanismo (con razón).
- **Razón dada**: «cada edición lo cambiaría».

**K-155**
- **Afirmación**: el modelo de `07`: «los modelos siguen siendo elementos en el árbol, pero tienen que poder definirse y proyectarse para poder auditarse» (requisito del usuario, textual en `07`).
- **Cita**: «**"los modelos siguen siendo elementos en el árbol, pero tienen que poder definirse y proyectarse para poder auditarse."**» (`docs/v2/07-modelos-como-nodos.md:10-12`)
- **Quién lo dice**: dueño (requisito del usuario «textual», sin fecha ni fuente). Documento superado en lo conceptual por `14 §18` (l.3-7).
- **Fecha**: sin fecha (pista S, 2026-10).
- **Tipo**: decisión (parcialmente reemplazada).
- **Razón dada**: ninguna.

**K-156**
- **Afirmación**: lectura del coordinador (no del dueño) sobre qué es el núcleo de sldb: dos mitades, los modelos y el grafo con su lenguaje de predicados; los cinco conceptos que sobreviven son modelo, ancla, arista, predicado y vista; lo que deja de hacer falta es la maquinaria del store.
- **Cita**: «El núcleo de sldb son dos mitades que en el código ya están juntas: **los modelos**… y **el grafo con su lenguaje**… Los cinco conceptos que sobreviven son modelo, ancla, arista, predicado y vista.» (`docs/v2/drafts/diseno-nucleo-sldb.md:125-128`)
- **Quién lo dice**: agente (Claude coordinador): «Lo que va en §3 a §6 son **elecciones mías**, no decisiones del dueño» (l.9-10).
- **Fecha**: 2026-11-17.
- **Tipo**: principio candidato (no confirmado); es lectura de sldb desde su código, relevante para sldb.
- **Razón dada**: ninguna directa. Sobre lo que sobra: «git dice qué archivo cambió; el modelo dice qué campo; lo que cruza documentos se calcula al preguntar» (l.143-144).

**K-157**
- **Afirmación**: el coordinador propone que un modelo declare una vez lectura, escritura (render), aristas, etiquetas y anclas, de modo que el lector y la receta de generación salgan los dos del modelo, como en sldb.
- **Cita**: «“Migrar bien los modelos” es, en mi lectura, que el lector y la receta de generación salgan los dos del modelo, como en sldb, y no de escribirlos a mano.» (`docs/v2/drafts/diseno-nucleo-sldb.md:139-141`)
- **Quién lo dice**: agente (Claude coordinador), pendiente de confirmación (§7 pregunta 1, l.260-266).
- **Fecha**: 2026-11-17.
- **Tipo**: pregunta abierta. Ver C-10.
- **Razón dada**: «en sldb sirve para leer y para escribir» (l.138-139).

**K-158**
- **Afirmación**: el coordinador propone no portar el tercer valor `incomplete` del lenguaje de predicados de sldb.
- **Cita**: «**El tercer valor (`incomplete`) no se porta.** Que una proposición pueda ser verdadera, falsa o desconocida es la pregunta abierta `D-G`… y AGENTS.md prohíbe implementar lo que depende de una decisión abierta.» (`docs/v2/drafts/diseno-nucleo-sldb.md:208-210`)
- **Quién lo dice**: agente (Claude coordinador).
- **Fecha**: 2026-11-17.
- **Tipo**: decisión del agente / pregunta abierta (D-G). Relación directa con sldb: el mismo tercer valor existe en sldb.
- **Razón dada**: «AGENTS.md prohíbe implementar lo que depende de una decisión abierta»; y «en sldb no lo produce ningún dato real» (l.210-211).

**K-159**
- **Afirmación**: lectura del coordinador sobre las anclas de sldb: el hash de un ancla depende del valor tras pasar por la clase pydantic, de modo que calcular `anchor_state` igual que sldb cruza la frontera con Python.
- **Cita**: «el valor no es lo que la plantilla extrae, sino lo que sale de pasarlo por la clase pydantic: `model_type(**extraído).model_dump(mode="json", exclude_none=True)`… Los valores por defecto y los validadores `before` de la clase entran en el hash.» (`docs/v2/drafts/diseno-nucleo-sldb.md:108-111`)
- **Quién lo dice**: agente (Claude coordinador), «lo comprobé en el código» (l.107); hecho de código de sldb en `472f1c80`, no verificado por el extractor.
- **Fecha**: 2026-11-17.
- **Tipo**: hecho de implementación (de sldb, sin verificar).
- **Razón dada**: ninguna.

**K-160**
- **Afirmación**: ADR de sldb citado: sldb es un producto con dos capas internas (texto y grafo); el grafo es una proyección, no una segunda fuente de verdad.
- **Cita**: «one product with two internal layers: a text layer and a graph layer… The grafo «was a projection with its own process, not a second source of truth»» (`docs/v2/drafts/diseno-nucleo-sldb.md:42-46`)
- **Quién lo dice**: ADR de sldb («aceptado por el dueño el 2026-09-20», citado por el coordinador); el extractor no abrió el ADR (`docs/architecture/sldb-absorbs-kgdb.md` en sldb).
- **Fecha**: 2026-09-20.
- **Tipo**: decisión (de sldb, vía cita).
- **Razón dada**: ninguna.

**K-161**
- **Afirmación**: preguntas abiertas vigentes al 2026-11-16: `D-G`, `M1e`, `F1-H3`, `16-det`, `U1`, `A1.1`, `P1-linea`, `RENOMBRAR`, `K1f-campo`, `LATIDO`, `S2b-anclas`, `RS1`; más `SERVE-4`, `GRAMATICA-CLJ`, `RAZON`, `PRUEBAS-ALMACEN`.
- **Cita**: «Siguen abiertas: `D-G`, `M1e`, `F1-H3`, `16-det`, `U1`, `A1.1`… `RENOMBRAR` (reformulada), `K1f-campo`, `LATIDO` (en parte), `S2b-anclas` y `RS1`.» (`docs/v2/drafts/preguntas-abiertas.md:5-7`)
- **Quién lo dice**: equipo.
- **Fecha**: 2026-11-16.
- **Tipo**: pregunta abierta.
- **Razón dada**: ninguna.

**K-162**
- **Afirmación**: D-G: eje de verdad en G: (a) literal del dueño (verdad = anclado/derivado, sentido = sinnvoll/...) o (b) P4 de codex (anclado/derivado como eje de soporte y además un valor operacional TRUE/FALSE/UNKNOWN).
- **Cita**: «(a) literal del dueño — verdad = anclado/derivado, sentido = sinnvoll/sinnlos/unsinnig; (b) P4 de codex — anclado/derivado es el eje de *soporte*, y además existe un valor operacional TRUE/FALSE/UNKNOWN» (`docs/v2/drafts/preguntas-abiertas.md:73`)
- **Quién lo dice**: equipo (pregunta abierta; (a) se atribuye al dueño).
- **Fecha**: 2026-10-09; vigente 2026-11-16.
- **Tipo**: pregunta abierta.
- **Razón dada**: ninguna.

**K-163**
- **Afirmación**: identidad de una clase entre revisiones: no es pregunta abierta; el dueño pidió conversar sobre el malentendido que la originó, y su contenido no está registrado.
- **Cita**: «**No es una pregunta abierta: la identidad de una clase entre revisiones.**… El dueño pidió conversar sobre el malentendido que originó esa pregunta. Su contenido no está registrado en ningún documento» (`docs/v2/drafts/preguntas-abiertas.md:60-66`)
- **Quién lo dice**: equipo; el dueño dijo la causa: «salía solamente de no entender qué estamos haciendo» (`sesion-2026-11-15.md:13-14`, resumido).
- **Fecha**: 2026-11-15.
- **Tipo**: decisión / hueco.
- **Razón dada**: «Una clase cambiada es otra clase» (14 §18.3).

**K-164**
- **Afirmación**: pregunta abierta `RAZON`: al borrar el journal el `--reason` de re-anclajes, cierres y marcas dejó de quedar registrado en ningún lugar; se perdió información.
- **Cita**: «el `--reason` de `docs reanchor|untrack|delete|mark|unmark` y el `:origin` de `models import` ya no quedan registrados en ningún sitio… es una pérdida de información hoy» (`docs/v2/drafts/preguntas-abiertas.md:87`)
- **Quién lo dice**: equipo (informe `2026-11-16-sin-rehacer-git-1`).
- **Fecha**: 2026-11-16.
- **Tipo**: hecho de implementación / pregunta abierta.
- **Razón dada**: «hace falta un lugar nuevo y no lo decidió».

## Contradicciones vistas

**C-01. ¿Qué es la identidad del nodo?**
- `docs/v2/01-orden-filosofico.md:77-79` (principio 3): «La identidad de un nodo es su contenido» y `docs/v2/02-sustrato-computacional.md:856` (inv. 2): `id(nodo) = hash(contenido canónico)`.
- `docs/v2/14-juego-del-lenguaje.md:7-9`: «La identidad del nodo no es el hash ni su anclaje estructural en la topología»; y `00-nucleo.md:37`: la identidad de la unidad es «propia, acuñada al marcarla».
- Los propios documentos lo declaran: `01:3-6`, `02:3-11`, `05-estado.md:140` (decisión 46). Sigue activa la tensión con el dueño textual: «dejemos de hablar de identidad porque confunde» (`sesion-2026-11-15.md:181`), mientras `14 §21` (l.458-460) fija reglas de id y `05-estado.md:20-22` todavía define el producto como «motor de versionado content-addressed». Duda del extractor: no hay documento posterior que reconcilie `§21` con «dejemos de hablar de identidad».

**C-02. Orden de autoridad entre documentos de kimun.**
- `docs/v2/README.md:25-27` pone `01` como orden 1 y `14` como orden 2.
- `docs/v2/14-juego-del-lenguaje.md:59-61` y el mismo README (l.26-27) dicen que `14` gana sobre `01 §4` principio 1 mientras no se integre la revisión.
- `docs/v2/README.md:24` pone los borradores de sesión (punto 0) por encima de `01` y `14`, mientras el mismo README llama «no autoritativo» al resto de `drafts/` (l.60). `00-nucleo.md` no figura en la tabla de autoridad (solo en «Empieza aquí», l.16-18).

**C-03. Generado = datos de instancia vs. materialización desde modelos.**
- `docs/v2/14-juego-del-lenguaje.md:279-281` (§18.9) y `05-estado.md:136` (decisión 42): en lo generado «la verdad son los datos de la instancia» y «el desk de este repo es generado».
- Dueño textual: «Pasarían a ser MATERIALIZACIONES DESDE MODELOS. Los documentos fuentes son los documentos fuentes de cualquier otro proyecto» (`sesion-2026-11-15.md:90-92`); y `14:281` ya corrige que el desk se trata como `source`. `05:136` conserva la frase vieja. `00-nucleo.md:61` («depende de sus datos y de su modelo de generación») queda entre ambas.

**C-04. Un solo pool vs. tres capas.**
- `docs/v2/01-orden-filosofico.md:66-69`: S, M y G son «un mismo pool de nodos», no tres almacenes.
- `docs/v2/14-juego-del-lenguaje.md:185-203`: tres capas con reglas distintas (caché, store estable, grafo como paquete aparte; la base no depende del grafo).
- `14:207` y `01:12-14` lo reconocen para la autoridad (principio 1); no queda explícito si la unicidad del pool de §3 también se revisó.

**C-05. Merkle por ruta e historia de archivos vs. «rehacer git» diferido.**
- `docs/v2/14-juego-del-lenguaje.md:307-319` («Principio del dueño (decisión 44)») define el Merkle del store estable por ruta sobre lo trackeado, y `02-sustrato-computacional.md` (§5, revisiones encadenadas).
- Dueño textual: «el "rehacer git" déjalo EXPLÍCITAMENTE diferido para después» (`sesion-2026-11-15.md:198`); `docs/v2/README.md:88-92` y `12-ecosistema-y-pendientes.md:82-89` lo reconcilian como diferido, sin reescribir `14 §20`. `01:76-77` («Toda mutación produce una revisión nueva con transacción, actor, motor y provenance») y `00:67` también describen un registro propio con historia, mientras el dueño dijo que «el journal y los planes como registro propio… sobran» y la historia la lleva git (`sesion-2026-11-15.md:114-125`, lectura del equipo l.123-126).

**C-06. kimun como producto sucesor vs. núcleo nuevo de SLDB.**
- `docs/v2/05-estado.md:106` (decisión 12) y `README.md:163`: «`kimun`: this product… successor of `sldb` v1 and `kgdb`»; «`sldb` v1 and `kgdb` are frozen».
- Dueño textual: «SLDB ya está publicado. Y kimun es un nombre que me gustaría reutilizar en otra cosa» (`sesion-2026-11-15.md:261`) y «kgdb mas que congelado, está integrado en sldb» (l.236); `05-estado.md:141` (decisión 47): «kimun reemplazará el núcleo de sldb». `traspaso-2026-11-17.md:9-10`: «El producto es SLDB… el nombre «kimun» queda libre». Además `traspaso-2026-11-17.md:175-177` cita documentos en SLDB_1 que dicen «kimun es solo referencia», contra el criterio del dueño.

**C-07. Autoridad del humano.**
- `docs/v2/14-juego-del-lenguaje.md:691` (decisión 35) y l.169: «el humano tiene la autoridad máxima».
- `docs/v2/drafts/capa-g-dudas.md:15-18` y `32-34`: «Kimun no es un store de lo que dice un humano. Lo que dice un humano puede estar mal»; el propio documento pone la decisión 35 en revisión. `00-nucleo.md:45`: «Registrar una afirmación, humana o producida por un modelo, no basta para establecerla».

**C-08. Unidad con id acuñado vs. declaraciones en Clojure con store derivado.**
- `docs/v2/14-juego-del-lenguaje.md:458-460, 471-473`: id único, acuñado, «estable de por vida», ULID persistido «en store, no caché».
- Dueño textual: las declaraciones deben vivir como Clojure con docstring tipado y «el store» ser solo «un índice derivado y reconstruible» (`sesion-2026-11-15.md:118-121`), «no está diseñado» (l.127-128). Duda del extractor: dónde se persistiría el id acuñado si el store pasa a ser derivado no se dice.

**C-09. Un símbolo por muchos signos vs. dos marcas son dos unidades.**
- `docs/v2/01-orden-filosofico.md:50-53`: «Muchos signos → un símbolo» y un solo nodo «el cielo es azul».
- `docs/v2/14-juego-del-lenguaje.md:450-453` (regla 4): «Dos marcas son dos unidades aunque lo leído sea idéntico, y lo mismo en dos fuentes son dos unidades». Y `fuentes-identidad.md:72-76`: el mismo hecho en dos fuentes son dos hechos. `01:3-6` ya marca superado «§2».

**C-10. Un modelo con plantilla de ida y vuelta vs. anclaje y generación distintos.**
- `docs/v2/14-juego-del-lenguaje.md:260-268`, `00-nucleo.md:49`: el template de v1 hacía las dos cosas; en kimun se separan y el round-trip deja de ser obligación.
- `docs/v2/drafts/diseno-nucleo-sldb.md:138-141, 165-171`: el coordinador propone que «el lector y la receta de generación salgan los dos del modelo, como en sldb» y que la misma plantilla extraiga y renderice (§4.1); lo marca como elección suya pendiente de confirmar (l.260-266).

**C-11. Estado de D0 en las cabeceras.**
- `docs/v2/14-juego-del-lenguaje.md:7-10`: la representación de la identidad «sigue por elaborar» y D0 pendiente; `01-orden-filosofico.md:5` y `02:3-7`: «Revisar el contrato antes de implementar K1».
- `docs/v2/14-juego-del-lenguaje.md:46-52` y `00-nucleo.md:37`: D0 «ya no abierta»; contrato derivado por el concilio el 2026-11-15. Las cabeceras de `01` y `02` no recogen la nota del 2026-11-15.

**C-12. Contenido: «no guarda el contenido» vs. `:content :inline`.**
- `docs/v2/00-nucleo.md:63` y `14-juego-del-lenguaje.md:191, 198-200`: no se conserva copia del ambiente.
- `docs/v2/14-juego-del-lenguaje.md:821` y `05-estado.md:121` (decisión 27): contenido por referencia «con `inline` por caso»/opcional por store. Duda del extractor: es una excepción declarada, no necesariamente contradicción, pero la proposición 6.2 de `00` no la menciona.

## Lo que no leí

- Fuera de alcance por mandato: `docs/archive/`, `runs/research/` (en particular `runs/research/2026-11-15/concilio/d0-contrato-sintesis.md`, origen de las reglas I1-I13 de `14 §21`; solo conozco su resumen en `14`), `runs/subagents/`, `docs/reviews/wittgenstein-superset/` (citados por `fuentes-identidad.md:133-135` y `preguntas-abiertas.md:73`).
- Hojeados solo con `head`/`grep`, no leídos completos: `docs/v2/02-sustrato-computacional.md` (leí cabecera, §2.1 de ULID, invariantes), `04-superficie-markdown.md`, `07-modelos-como-nodos.md`, `16-modelos-como-subgrafos.md` (cabecera y puntos de §1, §4, §5), `12-ecosistema-y-pendientes.md` (cabecera, nota «Rehacer git» y filas D0, K1, K2b, P1, M2, RS1, RS2, C2). No leí la tabla de consumidores de sldb v1 (l.157-190 de `12`).
- `05-estado.md`: leí las decisiones 1-56 y §4 completos; no leí §1-§2 línea por línea (solo cabecera, «Qué hay hoy», medidas).
- Borradores solo en cabecera o con grep de «»: `nucleo-astra.md`, `nucleo-claude.md`, `nucleo-critica-astra.md`, `nucleo-critica-claude.md`, `nucleo-revision-astra.md`; `plan-producto.md` (l.1-60 y grep; no leí «Avance» ni etapas 1-6); `traspaso-2026-11-17.md` (l.1-30, 105-180 y grep; no leí §0-§3 ni §7-§11); `diseno-evaluar.md`, `diseno-generar.md`, `diseno-leer.md`. `diseno-declaraciones.md` lo leí desde la l.8.
- No verifiqué contra el código de kimun ninguna afirmación de «estado implementado», ni contra el código o ADR de sldb las que cita `diseno-nucleo-sldb.md` (K-159, K-160).
- Bloqueos: ninguno de acceso. Las propias proposiciones de `00-nucleo` no dicen cuál es textual del dueño; por eso casi todas las fichas del grupo A quedan como «agentes resumiendo», y la separación dueño/agente por proposición no se pudo hacer más fino.
