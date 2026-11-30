# Los módulos del kernel

Estado: borrador, sin aprobar. Fecha: 2026-11-30.

Esta carpeta es la declaración de cada módulo del kernel: qué hace, qué recibe, qué entrega y
qué se cumple siempre. Es el spec del módulo, no del código de hoy. Cada página tiene las
mismas secciones, en el mismo orden: qué hace, qué no hace, entradas y salidas, qué necesita
de otros, invariantes, implementaciones que no cumplen, decisiones pendientes y abierto. Qué
archivo de código necesita a cuál no se dice aquí: eso se revisa con las herramientas de cada
lenguaje.

Un invariante es una sola frase que se puede comprobar, escrita con entradas y salidas. Lleva
un identificador que no cambia: tres letras del módulo y un número. Debajo dice dos cosas.
**Cómo se comprobaría** es una de tres: por comparación (se corre la misma secuencia en un
modelo de referencia y en el motor, y se compara; también cuando se compara un estado antes y
después), por propiedad (se generan entradas y se comprueba la frase sobre las salidas, sin
modelo), o no se puede con un test (y por qué). **En Lean** dice qué lo respalda en
`docs/spec/lean/`, y es una de tres: una ley o un teorema, con su archivo (una ley es algo que
el contrato le exige a la implementación, o una definición del modelo; un teorema sale de las
leyes); "por la forma de la operación" (en el modelo no se puede escribir mal, y eso no dice
nada de un motor real); o "sin respaldo". El Lean es una forma de comprobar, no la única.

## Los módulos

| Módulo | Archivo | Operaciones | Invariantes | Por comparación | Por propiedad | No se puede con un test | En Lean: ley o teorema | En Lean: por la forma | En Lean: sin respaldo | Decisiones pendientes |
|---|---|---|---|---|---|---|---|---|---|---|
| Puertos | `docs/spec/modulos/puertos.md` | 12 | 37 | 12 | 19 | 6 | 31 | 6 | 0 | 2 |
| Errores y hallazgos | `docs/spec/modulos/errores-y-hallazgos.md` | 4 | 40 | 5 | 32 | 3 | 33 | 7 | 0 | 3 |
| Grafo | `docs/spec/modulos/grafo.md` | 10 | 30 | 4 | 26 | 0 | 28 | 2 | 0 | 10 |
| Árboles | `docs/spec/modulos/arboles.md` | 12 | 20 | 1 | 18 | 1 | 15 | 4 | 1 | 2 |
| Consulta | `docs/spec/modulos/consulta.md` | 3 | 19 | 8 | 10 | 1 | 18 | 1 | 0 | 3 |
| Anclaje | `docs/spec/modulos/anclaje.md` | 4 | 40 | 1 | 39 | 0 | 37 | 3 | 0 | 4 |
| Proyección | `docs/spec/modulos/proyeccion.md` | 4 | 24 | 4 | 20 | 0 | 22 | 2 | 0 | 5 |
| Sostén | `docs/spec/modulos/sosten.md` | 3 | 20 | 6 | 14 | 0 | 18 | 2 | 0 | 4 |
| Acción | `docs/spec/modulos/accion.md` | 1 | 16 | 4 | 11 | 1 | 15 | 1 | 0 | 6 |
| Extremo a extremo | `docs/spec/modulos/extremo-a-extremo.md` | 7 | 9 | 3 | 6 | 0 | 9 | 0 | 0 | 3 |
| **Total** | | 60 | 255 | 48 | 195 | 12 | 226 | 28 | 1 | 42 |

Los identificadores: `PUE`, `HAL`, `GRA`, `ARB`, `CON`, `ANC`, `PRO`, `SOS`, `ACC`, y `E2E` para
los de extremo a extremo.

La última fila no es un módulo: son los invariantes del sistema entero
(`docs/spec/modulos/extremo-a-extremo.md`). Dicen si los módulos juntos funcionan. Cada uno
lista los invariantes de módulo de los que depende.

Un invariante que cambia de módulo conserva su texto y recibe un identificador nuevo en el
módulo de destino. En el de origen queda una línea "pasó a". Un identificador no se reutiliza.
Pasaron de Grafo a Anclaje: GRA-7, GRA-8, GRA-12, GRA-13, GRA-14, la mitad de GRA-24 y GRA-28
(ahora ANC-18 a ANC-24). Pasaron de Grafo a Acción: GRA-10 y GRA-17 (ahora ACC-12 y ACC-13).

Las decisiones de la tabla no son todas distintas: una misma decisión de `docs/spec/lean/README.md`
aparece en cada módulo al que afecta.

Sin respaldo en Lean quedaron dos: ARB-15 (resolver entrega todas las partes de una dirección
ambigua) y ACC-9 (una regla cuya condición no se pudo mirar no hace nada).

## Lo que cruza módulos

Lo primero que cruza módulos son los nueve invariantes de extremo a extremo, E2E-1 a E2E-9,
en `docs/spec/modulos/extremo-a-extremo.md`. Están los nueve probados a partir de los
contratos. E2E-2 lleva una condición que no sale del contrato de Árboles (direcciones
estables). E2E-10, el documento con partes, espera una decisión de JP.

### Invariantes que dependen de un invariante de otro módulo

| Invariante | Depende de | Por qué |
|---|---|---|
| CON-12 | GRA-18 | limpiar y rehacer no tocan lo declarado |
| ANC-20, ANC-21, ANC-22 | GRA-11, GRA-31 | anclar, anclar de nuevo y notar un cambio son crear un nodo y anotar |
| ANC-24 | GRA-26 | un ancla es un hecho observado, y no se quita |
| ANC-25 | que el sistema no exponga anotar una observación a mano | Grafo la acepta de cualquiera |
| ANC-14 | ANC-20 | qué deja anclar en el grafo |
| ANC-15 | ANC-22, ANC-29 | notar un cambio sigue a comprobar |
| PRO-4 | ANC-20 | el ancla guarda el contenido que se pasó |
| PRO-11, PRO-12 | ARB-7 | la fuente es lo de antes, la parte y lo de después |
| PRO-13 | ANC-21 | qué deja anclar de nuevo en el grafo |
| PRO-15 | la búsqueda de Anclaje (ANC-3 a ANC-6 la usan) | editar y comprobar tienen que ver la misma parte |
| SOS-5 | CON-10 | preparar deja listo |
| SOS-11 | GRA-2, GRA-18 | el estado no mira lo calculado, ni el orden ni los contadores |
| SOS-3, SOS-6 | ANC-29, ANC-15 | "cayó" usa "cambió afuera", que define Anclaje |
| ACC-2, ACC-4 | ACC-13, CON-11 | qué deja actuar; de dónde sale la regla |
| ACC-5, ACC-8 | ACC-12 | una regla retirada o sin creador no actúa |
| ACC-12, ACC-13 | GRA-3, GRA-6 | actuar es decir como propuesta |
| ACC-7 | CON-10 | hace falta un estado listo |
| ACC-10 | CON-15, SOS-15 | preguntar no cambia lo que se ve |
| GRA-23, GRA-27 | PUE-27 | ninguna identidad se entrega dos veces |
| ANC-39, ANC-40 | ARB-5, ARB-18 | la dirección que Árboles entrega se puede leer y resuelve a su parte |
| ANC-1 a ANC-12 | PUE-1 | lo único que Anclaje sabe del afuera es lo que el disco contesta |
| PRO-6, PRO-21, PRO-23, PRO-24 | PUE-1, PUE-3, PUE-4, PUE-5 | leer lo que hay, leer después de escribir, no tocar otra fuente, una escritura fallida no cambia nada |
| GRA-37, GRA-38 | PUE-26, PUE-27 | el instante avanza y la identidad es nueva |
| HAL-20, HAL-21 | HAL-18, HAL-19 | lo cumplen los reportes de Grafo, Anclaje, Proyección y Acción |

Dependencias que una página dice y los invariantes no usan:

- **Consulta, Sostén, Acción y Grafo.** Sus invariantes hablan de "lo que se ve del grafo".
  Salvo SOS-11, ninguno pone GRA-2 como condición. Sin GRA-2, lo que se ve puede no ser lo
  que se hizo, y esos invariantes se cumplen sobre un grafo que no guarda nada.
- **Anclaje y Árboles.** Resuelto: toda parte que Árboles entrega se puede anclar (ANC-39,
  ANC-40), y eso usa ARB-5 y ARB-18.
- **Árboles y Grafo.** `docs/spec/mecanismos/modulos.md` dice que Árboles usa a Grafo. Ningún
  invariante de Árboles lo usa. Depende de la decisión sobre la estructura de un documento.
- **Sostén y Anclaje.** Resuelto a medias. Sostén usa "cambió afuera", que define Anclaje
  (ANC-29). Falta que alguien haya comprobado y aplicado, y eso no lo declara nadie.

### Un solo vocabulario

Antes había varias definiciones de lo mismo. Ahora hay una de cada una, en el vocabulario base
(`docs/spec/modulos/errores-y-hallazgos.md`), que no depende de ningún módulo.

- **"Hay, no hay, no pude".** Una sola: la lectura de tres casos, con motivo (HAL-40). La
  usan los puertos, Anclaje y Proyección. Anclaje ya no tiene las suyas.
- **"No se pudo mirar".** Uno solo: la vista, que no se puede construir sin un aviso que diga
  por qué (HAL-33). Lo usan evaluar una condición (Consulta), el estado de un nodo (Sostén) y
  comprobar (Anclaje). Editar (Proyección) lo dice en su reporte.
- **"Fiel" y "honesta".** Una sola: la respuesta honesta (HAL-35). La usan Consulta y Sostén.
- **Cómo termina una operación.** Una sola forma: el reporte, con tres resultados (se hizo, no
  hacía falta, no se hizo) y sus avisos. Lo entregan las operaciones de Grafo, Anclaje,
  Proyección y Acción. Un "no se hizo" trae al menos un aviso (HAL-29). Los puertos contestan
  "listo" o "no pude" con motivo, y el módulo que llamó al puerto arma el aviso.
- **"Lo no mirado".** Toda respuesta de Consulta y de Sostén trae un aviso por cada cosa que
  dice que quedó sin mirar (CON-18, SOS-17).
- **Quién clasifica.** Un módulo no pone la clase de un hallazgo: arma avisos sin clase. La
  clase la pone quien expone la operación, con la política del store (HAL-37).
- **"No se hizo" ya no exige un error.** Un choque al editar es "no se hizo" por cómo están
  las cosas afuera, y eso nunca es un error. Las dos reglas no se podían cumplir juntas
  (HAL-18).
- **"Movido".** Resuelto. Queda solo para el estado de Sostén. Que el ancla de un nodo notó un
  cambio se llama "cambió afuera" y es de Anclaje.
- **Qué es un cambio.** Resuelto para comprobar y notar: los dos son de Anclaje y deciden por
  lo que la regla observa (ANC-19). Editar (Proyección) sigue comparando el contenido exacto,
  a propósito: un cambio solo de formato puede ser "igual" para comprobar y choque para
  editar.
- **La huella.** Resuelto: es de Anclaje, función del contenido y de la regla (ANC-13), y es
  solo un atajo. Grafo ya no la conoce. `docs/spec/mecanismos/modulos.md` la pone en Árboles.

### Quién entrega cada cosa

Antes varias cosas llegaban "como parámetro" sin que nadie dijera que las entregaba. Ahora:

| Cosa | Dueño | Dónde está dicho |
|---|---|---|
| La huella (función de resumen) | Anclaje. Es cálculo puro, no un puerto. Puertos no la entrega (PUE-34) | ANC-13; `ModuloAnclaje.resumen` |
| Leer y escribir un "dónde" | Árboles. Quien emite las direcciones es quien las lee | ARB-18, ARB-19 |
| Abrir y escribir una fuente | el puerto de disco. Anclaje y Proyección dan por cumplido su contrato | PUE-1, PUE-3, PUE-4, PUE-5; ANC-39, PRO-21, PRO-23 |
| El reloj y las identidades | los puertos de reloj y de identidades. Grafo los toma de ahí | GRA-37, GRA-38; PUE-26, PUE-27 |
| El ancla vigente de un nodo | Anclaje | ANC-20, ANC-21 |
| Aplicar lo que se decide | cada módulo aplica lo suyo: Anclaje y Proyección en el grafo, Proyección además en el disco | ANC-1, PRO-6, PRO-21 |
| Informar cómo terminó una operación | cada módulo, con su reporte | HAL-29, GRA-34, ANC-35, PRO-19, ACC-14 |
| Armar el aviso de un "no pude" de un puerto | el módulo que llamó al puerto | HAL-30 |
| Clasificar un aviso | quien expone la operación, con la política del store | HAL-37 |
| Las reglas de lectura | son contenido declarado, como una regla o una consulta guardada. No son código del kernel. Abierto: dónde se declaran | `docs/spec/modulos/anclaje.md`, "Abierto" |
| El principio 5 (los tipos salen de lo que entró) | no es del kernel. Lo garantiza la librería de modelos | ver abajo |

**El principio 5.** No es del kernel. Lo garantiza la librería de modelos. JP: "los modelos son
pydantic y pueden declarar sus propios tests en pydantic mismo". Cada modelo declara sus
propias comprobaciones. El kernel solo garantiza que para entrar no se exige un tipo (ANC-27,
ARB-14).

Lo que sigue sin dueño, y por qué no es evidente:

- **El lenguaje de consultas** (Consulta) y **el lenguaje de reglas** (Acción). Llegan como
  parámetro. `docs/spec/mecanismos/modulos.md` dice "un solo lenguaje" y no dice cuál ni dónde
  vive su definición. Hay tres candidatos en kimun y dos en sldb.
- **Las proyecciones** (Proyección). Son contenido declarado, como las reglas de lectura. No
  está dicho dónde se declaran.
- **Los cálculos** (Grafo, rehacer lo calculado). Ni Sostén ni Consulta guardan nada
  calculado, así que ningún módulo entrega un cálculo. Depende de si el estado de Sostén se
  guarda como hecho calculado.
- **Cómo se parte cada tipo de fuente** (Árboles). Es de cada lenguaje. Falta decir si un
  lenguaje es una librería o contenido declarado, y cómo usa sintaxis: analizar de Puertos.
- **La política del store** (Hallazgos). Es de la administración del store, fuera del kernel.
- **El autor.** Casi todas las operaciones lo reciben. Ningún módulo dice de dónde sale ni
  quién comprueba que es quien dice ser. Es de la cara que expone, o de un módulo de
  identidad que no existe.
- **Quién expone.** Las operaciones entregan su reporte; clasificarlo y mostrarlo es de una
  cara (línea de comandos, MCP), fuera del kernel.
- **Quién pide comprobar, y quién ejecuta una regla y cuándo.** Anclaje espera que le pidan
  notar un cambio y Acción solo tiene "ejecutar ahora". Es el disparador, que
  `docs/spec/abiertos/hooks.md` nombra y no está aprobado.
- **Cómo pregunta una condición por un estado de Sostén.** O Consulta depende de Sostén, que
  va contra el orden del kernel, o el estado se guarda como hecho calculado. Es decisión.
- **Buscar la parte de un ancla.** Proyección usa la misma búsqueda que Anclaje. Es una
  función que los dos comparten, no una operación de Anclaje.

Y al revés, lo que un módulo entrega y ninguno da por cumplido:

- **sintaxis: analizar** (Puertos). Árboles deja la partición a "cada lenguaje" y no nombra
  ese puerto.
- **Las cuatro operaciones de git** (Puertos). `docs/spec/mecanismos/modulos.md` dice que
  Anclaje habla con git. Anclaje no lo usa.
- **motor: guardar, leer y listar** (Puertos). Ningún invariante de Grafo dice que lo que se
  ve quedó guardado.

### Lo que este spec contradice del spec general

Ya corregido en `docs/spec/mecanismos/modulos.md`: la huella es de Anclaje, Proyección
necesita a Puertos, y Grafo guarda sin leer lo que otro módulo anota.

Sigue abierto, porque depende de una decisión de JP:

- `docs/spec/mecanismos/modulos.md` dice que Árboles depende de Grafo y de Puertos y que
  entrega "un árbol hecho de nodos y relaciones". Aquí Árboles no da por cumplido ningún
  contrato: el árbol leído es un valor de afuera. Depende de la decisión sobre la estructura
  de un documento.
- `docs/spec/mecanismos/modulos.md` no tiene el principio 5 en su tabla. Aquí queda dicho que
  no es del kernel.

## Lo que falta

Qué partes de `docs/spec/principios/fundamentos.md` no tienen ningún invariante en ningún
módulo.

- **Principio 1, el valor sale de las relaciones.** Está: toda relación tiene quién la
  declaró (GRA-22) y solo aparece con relacionar (GRA-24). Falta: "que dos cosas sean la misma
  es también una relación, que alguien declara", y no unir cosas porque se llaman igual. Que
  anclar dos veces lo mismo da dos nodos ya es invariante de Anclaje (ANC-26). Lo demás es la
  decisión 8.
- **Principio 2, signo y símbolo.** Está: la proyección con reglas dichas que se comprueba
  volviendo (PRO-1, PRO-2, PRO-4, ARB-1). Falta: qué conserva y cuánto pierde una proyección
  (decir qué conserva no tiene invariante); un documento con partes que se recupera entero o
  por secciones (E2E-10, pendiente de decisión); editar por una proyección con pérdida; y que el grafo es también una
  proyección.
- **Principio 3, adentro y afuera.** Está: Puertos entero, Anclaje entero, la identidad
  (GRA-23, GRA-25, GRA-27). "Se siente solo lo que tiene sensor" ya es invariante de Anclaje
  (ANC-18, ANC-25). Falta: quién comprueba las anclas y cuándo, sin lo cual una perturbación
  no llega a la red.
- **Principio 4, el sistema actúa, también sobre sí mismo.** Está: una regla propone, con
  autor (ACC-1 a ACC-10). Falta casi todo lo demás: que una regla, un modelo o una acción sean
  nodos y relaciones (hoy la regla es un texto); que una acción "se sostiene o cae como los
  demás" (un hecho no dice qué regla lo produjo); que el sistema corrija y no solo avise; qué
  dispara una acción; y que una perturbación termine en un ajuste (nada une comprobar con
  ejecutar).
- **Principio 5, los tipos salen de lo que entró.** No es del kernel: lo garantiza la librería
  de modelos (ver "Quién entrega cada cosa"). El kernel garantiza solo que para entrar no se
  exige un tipo (ANC-27, ARB-14), y el cruce de dos ejes (CON-14).
- **Principio 6, todo lo dicho es dicho por alguien.** Está: un cálculo no declara (GRA-4,
  GRA-21), toda relación tiene quién la declaró (GRA-22), toda propuesta de una regla tiene
  autor (ACC-4). Falta: un invariante que diga que todo hecho tiene autor; "en qué se apoya"
  un hecho (decisión 1); y el autor de un hallazgo, si se registra.
- **Principio 7, saber algo es poder sostenerlo.** Está: Sostén entero, y que nada observado
  ni declarado se quita (GRA-26). Un cambio ya es local para los cuatro estados (SOS-20, E2E-1). Falta: grados y zonas de certeza más allá de contar; "para dudar de una
  zona hay que dejar firme otra"; y los cuatro estados no están aprobados.
- **Principio 8, se consulta, no se contempla.** Está: Consulta entera, las tres respuestas de
  Puertos, las lecturas de Hallazgos (HAL-22 a HAL-25). Falta: una consulta que cruza stores;
  Anclaje, Proyección y Acción ya dicen por qué cuando no pudieron
  mirar (ANC-35, ANC-36, PRO-19, ACC-14).

Dos módulos no salen de un principio solo: Errores y hallazgos sale de la regla de JP del
2026-11-28 (`docs/spec/mecanismos/estado-y-git.md`) y del principio 8; Puertos, del
principio 3.

Lo que `docs/spec/principios/fundamentos.md` deja para los niveles 2 y 3 y aquí tampoco
tiene invariante: los stores (un nombre vale en su store, relaciones entre stores), juntar y
sintetizar, y los hooks.
