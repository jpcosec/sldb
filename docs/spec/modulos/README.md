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
| Puertos | `docs/spec/modulos/puertos.md` | 12 | 34 | 12 | 18 | 4 | 30 | 4 | 0 | 2 |
| Errores y hallazgos | `docs/spec/modulos/errores-y-hallazgos.md` | 4 | 28 | 2 | 24 | 2 | 24 | 4 | 0 | 2 |
| Grafo | `docs/spec/modulos/grafo.md` | 13 | 30 | 2 | 28 | 0 | 28 | 2 | 0 | 14 |
| Árboles | `docs/spec/modulos/arboles.md` | 10 | 17 | 1 | 15 | 1 | 12 | 4 | 1 | 2 |
| Consulta | `docs/spec/modulos/consulta.md` | 3 | 17 | 8 | 8 | 1 | 16 | 1 | 0 | 3 |
| Anclaje | `docs/spec/modulos/anclaje.md` | 3 | 17 | 1 | 16 | 0 | 15 | 2 | 0 | 3 |
| Proyección | `docs/spec/modulos/proyeccion.md` | 4 | 17 | 3 | 14 | 0 | 15 | 2 | 0 | 5 |
| Sostén | `docs/spec/modulos/sosten.md` | 3 | 16 | 6 | 10 | 0 | 15 | 1 | 0 | 4 |
| Acción | `docs/spec/modulos/accion.md` | 1 | 11 | 2 | 8 | 1 | 9 | 1 | 1 | 6 |
| **Total** | | 53 | 187 | 37 | 141 | 9 | 164 | 21 | 2 | 41 |

Los identificadores: `PUE`, `HAL`, `GRA`, `ARB`, `CON`, `ANC`, `PRO`, `SOS`, `ACC`.

Las 41 decisiones no son 41 distintas: una misma decisión de `docs/spec/lean/README.md`
aparece en cada módulo al que afecta.

Sin respaldo en Lean quedaron dos: ARB-15 (resolver entrega todas las partes de una dirección
ambigua) y ACC-9 (una regla cuya condición no se pudo mirar no hace nada).

## Lo que cruza módulos

### Invariantes que dependen de un invariante de otro módulo

| Invariante | Depende de | Por qué |
|---|---|---|
| CON-12 | GRA-18 | limpiar y rehacer no tocan lo declarado |
| ANC-14 | GRA-12 | qué deja anclar en el grafo |
| ANC-15 | GRA-7, GRA-8, GRA-14 | notar un cambio decide por la huella |
| PRO-4 | GRA-12 | el ancla guarda el contenido que se pasó |
| PRO-11, PRO-12 | ARB-7 | la fuente es lo de antes, la parte y lo de después |
| PRO-13 | GRA-13 | qué deja anclar de nuevo en el grafo |
| PRO-15 | la búsqueda de Anclaje (ANC-3 a ANC-6 la usan) | editar y comprobar tienen que ver la misma parte |
| SOS-5 | CON-10 | preparar deja listo |
| SOS-11 | GRA-2, GRA-18 | el estado no mira lo calculado |
| SOS-3, SOS-6 | ANC-15 | "cayó" se lee de un hecho que solo existe si alguien aplicó lo que Anclaje entregó |
| ACC-2, ACC-4 | GRA-17, CON-11 | qué deja actuar; de dónde sale la regla |
| ACC-5, ACC-8 | GRA-10 | una regla retirada o sin creador no actúa |
| ACC-7 | CON-10 | hace falta un estado listo |
| ACC-10 | CON-15, SOS-15 | preguntar no cambia lo que se ve |
| GRA-23, GRA-27 | PUE-27 | ninguna identidad se entrega dos veces |
| HAL-20, HAL-21 | HAL-18, HAL-19, que se le exigen a otros módulos | ningún otro módulo los declara |

Cuatro dependencias que una página dice y los invariantes no usan:

- **Consulta, Sostén, Acción y Grafo.** Sus invariantes hablan de "lo que se ve del grafo".
  Salvo SOS-11, ninguno pone GRA-2 como condición. Sin GRA-2, lo que se ve puede no ser lo
  que se hizo, y esos invariantes se cumplen sobre un grafo que no guarda nada.
- **Anclaje y Árboles.** Anclaje usa leer, resolver y el contenido. Ningún invariante de
  Anclaje pone como condición uno de Árboles.
- **Árboles y Grafo.** `docs/spec/mecanismos/modulos.md` dice que Árboles usa a Grafo. Ningún
  invariante de Árboles lo usa. Depende de la decisión sobre la estructura de un documento.
- **Sostén y Anclaje.** `docs/spec/mecanismos/modulos.md` dice que Sostén depende de Anclaje.
  Sostén lee el cambio desde el grafo. Lo que necesita es que alguien haya comprobado y
  aplicado, y eso no lo declara nadie.

### Respuestas que dos módulos definen por separado y deberían ser una

- **"Hay, no hay, no pude".** Puertos contesta "hay esto", "no hay", "no pude" con motivo.
  Anclaje recibe el afuera con otras tres respuestas (texto, "no está", "no se pudo abrir"),
  sin motivo. Y la búsqueda de una parte tiene otras tres (una, ninguna, no se pudo).
- **"No se pudo mirar".** Consulta lo dice en el alcance, con el porqué. Evaluar una condición
  lo dice con su propia respuesta. Sostén tiene la suya para el estado de un nodo. Anclaje
  (comprobar) y Proyección (editar) lo dicen sin porqué.
- **"Fiel" y "honesta".** Consulta define una respuesta honesta. Sostén define una respuesta
  fiel. Dicen lo mismo: no inventa; si miró todo, no se le escapó nada; si no pudo mirar, no
  entrega nada.
- **Cómo termina una operación.** Hallazgos define tres resultados: se hizo, no hacía falta,
  no se hizo. Puertos contesta "listo" o "no pude". Grafo no contesta: deja el grafo igual.
  Anclaje entrega una operación o nada. Proyección contesta escribir, choque o no se pudo.
  Acción no entrega nada. Ninguno usa el informe de Hallazgos.
- **"Lo no mirado".** Hallazgos lo lleva en cada hallazgo. Consulta lo lleva en el alcance.
  HAL-22 y HAL-23 los atan, pero ninguna respuesta de Consulta o de Sostén trae hallazgos.
- **"Movido".** En el modelo del grafo, el ancla de un nodo notó un cambio. En Sostén, el
  estado de un nodo al que se le cayó un apoyo y le queda otro.
- **Qué es un cambio.** Comprobar (Anclaje) compara lo que la regla observa. Notar un cambio
  (Grafo) compara huellas. Editar (Proyección) compara el contenido exacto. Un cambio con la
  misma huella lo ve comprobar y no queda en el grafo. Un cambio solo de formato puede ser
  "igual" para comprobar y choque para editar.
- **La huella.** En Anclaje es función del contenido y de la regla (ANC-13). En Grafo es un
  dato que trae quien llama (GRA-12). `docs/spec/mecanismos/modulos.md` la pone en Árboles.

### Lo que un módulo necesita y ninguno declara que entrega

- **La función de resumen.** Anclaje y Proyección la necesitan para la huella. La página
  anterior de Anclaje decía que es de Puertos. Puertos dice que no calcula huellas ni
  normaliza texto (PUE-34).
- **Las reglas de lectura** y **cómo se lee un "dónde"**. Las necesitan Anclaje y Proyección.
  Nadie las entrega.
- **Abrir una fuente.** Árboles recibe el texto ya leído y dice que abre quien llama. Anclaje
  y Proyección reciben el afuera ya abierto. Ninguno declara que llama a disco: leer de
  Puertos, ni exige lo que Puertos promete (PUE-1).
- **Aplicar lo que se entrega.** Anclaje entrega operaciones de Grafo y no las aplica.
  Proyección entrega un texto para una fuente y una operación de Grafo, y no escribe ni aplica.
  Ningún módulo declara que las aplica, ni que el archivo y el grafo cambian juntos.
- **Buscar la parte de un ancla.** Proyección lo pide a Anclaje. No es una de las tres
  operaciones de Anclaje.
- **El ancla vigente de un nodo.** Anclaje y Proyección la piden a Grafo. Grafo entrega "ver",
  el grafo entero. No hay una operación para un ancla.
- **El lenguaje de consultas** (Consulta), **el lenguaje de reglas** (Acción), **las
  proyecciones** (Proyección), **los cálculos** (Grafo, rehacer lo calculado) y **cómo se parte
  cada tipo de fuente** (Árboles). Llegan como parámetro. No está dicho de qué módulo son.
- **La política del store** (Hallazgos). Es de la administración del store, fuera del kernel.
- **El autor.** Casi todas las operaciones de Grafo, Anclaje y Proyección lo reciben. Ningún
  módulo dice de dónde sale ni quién comprueba que es quien dice ser.
- **Quién informa.** Hallazgos exige cosas a "toda operación que informa" (HAL-18 a HAL-25).
  Grafo dice que informar una operación que no se hizo "es de quien la expone". Ningún módulo
  declara que expone ni que informa.
- **Quién clasifica un "no pude" de un puerto.** Puertos dice que es de quien llama, con
  Hallazgos. Hallazgos tiene el origen "falla" para eso. Ningún módulo declara hacerlo.
- **Quién ejecuta una regla y cuándo.** Acción solo tiene "ejecutar ahora".
- **Cómo pregunta una condición por un estado de Sostén.** Acción lo necesita. Ni Consulta ni
  Sostén dicen que el estado se pueda pedir desde una consulta.

Y al revés, lo que un módulo entrega y ninguno declara que necesita:

- **sintaxis: analizar** (Puertos). Árboles deja la partición a "cada lenguaje" y no nombra
  ese puerto. `docs/spec/mecanismos/modulos.md` dice que Árboles habla con tree-sitter.
- **Las cuatro operaciones de git** (Puertos). `docs/spec/mecanismos/modulos.md` dice que
  Anclaje habla con git. La página de Anclaje no lo usa.
- **motor: guardar, leer y listar** (Puertos). Grafo dice que los usa, pero ningún invariante
  de Grafo pone como condición uno de Puertos. Consulta "habla con el motor" según
  `docs/spec/mecanismos/modulos.md`, y su página no lo dice.
- **reloj: ahora** (Puertos). Grafo dice que lo usa. El modelo lleva su propio reloj.

## Lo que falta

Qué partes de `docs/spec/principios/fundamentos.md` no tienen ningún invariante en ningún
módulo.

- **Principio 1, el valor sale de las relaciones.** Está: toda relación tiene quién la
  declaró (GRA-22) y solo aparece con relacionar (GRA-24). Falta: "que dos cosas sean la misma
  es también una relación, que alguien declara", y no unir cosas porque se llaman igual. Está
  probado sobre el modelo (anclar dos veces lo mismo da dos nodos) y no es invariante de
  ningún módulo. Es la decisión 8.
- **Principio 2, signo y símbolo.** Está: la proyección con reglas dichas que se comprueba
  volviendo (PRO-1, PRO-2, PRO-4, ARB-1). Falta: qué conserva y cuánto pierde una proyección
  (decir qué conserva no tiene invariante); un documento con partes que se recupera entero o
  por secciones; editar por una proyección con pérdida; y que el grafo es también una
  proyección.
- **Principio 3, adentro y afuera.** Está: Puertos entero, Anclaje entero, la identidad
  (GRA-23, GRA-25, GRA-27). Falta: "se siente solo lo que tiene sensor" como invariante de un
  módulo (toda observación tiene su ancla está probado sobre el modelo y no está en Grafo ni
  en Anclaje); y quién comprueba las anclas y cuándo, sin lo cual una perturbación no llega a
  la red.
- **Principio 4, el sistema actúa, también sobre sí mismo.** Está: una regla propone, con
  autor (ACC-1 a ACC-10). Falta casi todo lo demás: que una regla, un modelo o una acción sean
  nodos y relaciones (hoy la regla es un texto); que una acción "se sostiene o cae como los
  demás" (un hecho no dice qué regla lo produjo); que el sistema corrija y no solo avise; qué
  dispara una acción; y que una perturbación termine en un ajuste (nada une comprobar con
  ejecutar).
- **Principio 5, los tipos salen de lo que entró.** Está solo lo primero: para entrar no se
  exige un tipo (ARB-14: leer no falla; anclar no pide tipo), y el cruce de dos ejes
  (CON-14). Falta todo lo demás: qué es un modelo, variación, herencia y composición; el papel
  de un hecho (observación, requisito, decisión); que haya muchos ejes independientes; y que
  textos con mucha y con poca forma no se tratan igual. Los modelos quedaron fuera del kernel.
- **Principio 6, todo lo dicho es dicho por alguien.** Está: un cálculo no declara (GRA-4,
  GRA-21), toda relación tiene quién la declaró (GRA-22), toda propuesta de una regla tiene
  autor (ACC-4). Falta: un invariante que diga que todo hecho tiene autor; "en qué se apoya"
  un hecho (decisión 1); y el autor de un hallazgo, si se registra.
- **Principio 7, saber algo es poder sostenerlo.** Está: Sostén entero, y que nada observado
  ni declarado se quita (GRA-26). Falta: que un cambio es local para los cuatro estados (está
  probado para "en duda"); grados y zonas de certeza más allá de contar; "para dudar de una
  zona hay que dejar firme otra"; y los cuatro estados no están aprobados.
- **Principio 8, se consulta, no se contempla.** Está: Consulta entera, las tres respuestas de
  Puertos, las lecturas de Hallazgos (HAL-22 a HAL-25). Falta: una consulta que cruza stores;
  y que Anclaje, Proyección y Acción digan por qué cuando no pudieron mirar.

Dos módulos no salen de un principio solo: Errores y hallazgos sale de la regla de JP del
2026-11-28 (`docs/spec/mecanismos/estado-y-git.md`) y del principio 8; Puertos, del
principio 3.

Lo que `docs/spec/principios/fundamentos.md` deja para los niveles 2 y 3 y aquí tampoco
tiene invariante: los stores (un nombre vale en su store, relaciones entre stores), juntar y
sintetizar, y los hooks.
