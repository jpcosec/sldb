# Módulo Árboles

Estado: borrador, sin aprobar. Fecha: 2026-11-30. Es el spec del módulo, no del código de hoy.
Una forma de comprobarlo está en `docs/spec/lean/SldbSpec/Modulos/Arboles.lean`.

## Qué hace

Lee una fuente como árbol de partes y la vuelve a escribir igual. Vale para todo tipo de
fuente: código, YAML, texto con forma, texto libre. Los dos árboles, el del código y el del
texto, son igual de nucleares (JP).

Un árbol tiene forma de grafo: partes unidas por relaciones de estructura, que dicen qué
contiene a qué y en qué orden.

Un documento sin modelo es un árbol de partes.

## Qué no hace

- No conoce modelos ni documentos.
- No abre archivos: recibe el texto ya leído. Abrir es de Puertos.
- No crea nodos. El árbol leído es un valor de afuera y sus partes no tienen identidad del
  store. Entra al grafo solo lo que alguien ancla.
- No calcula huellas. Entrega el contenido exacto de cada parte; la huella es de Anclaje.
- No decide cómo se parte cada tipo de fuente. Eso lo trae cada lenguaje, y un lenguaje nuevo
  no toca el kernel. Los invariantes son lo que todo lenguaje cumple.
- No falla al leer. Lo que no se puede partir queda como una sola parte con todo el texto.

## Entradas y salidas

| Operación | Recibe | Entrega | Qué cambia |
|---|---|---|---|
| leer | el texto de una fuente | su árbol. Nunca falla | nada |
| escribir | un árbol | el texto | nada |
| la raíz | un árbol | la parte que es la fuente entera | nada |
| los hijos | un árbol, una parte | las partes que contiene, en orden. Ninguna si no contiene partes | nada |
| el contenido | un árbol, una parte | el texto exacto de la parte, con lo que tenga adentro | nada |
| el contexto | un árbol, una parte | lo que hay en la fuente antes de la parte y lo que hay después | nada |
| la dirección | un árbol, una parte | cómo encontrar esa parte | nada |
| resolver | un árbol, una dirección | las partes que la dirección nombra: ninguna, una o varias | nada |
| reemplazar | un árbol, una parte, un contenido nuevo | el texto de la fuente con solo esa parte cambiada | nada. Entrega un texto; no lo escribe en ningún lado |
| estar dentro | un árbol, dos partes | si la segunda está dentro de la primera, o no | nada |
| dónde | una fuente (su nombre) y una dirección | el texto que guarda un ancla: la fuente y la dirección escritas juntas | nada |
| lugar | el texto de un "dónde" | la fuente y la dirección que dice, o nada si no sabe leerlo | nada |

### Parte y dirección

Una **parte** solo vale dentro del árbol del que salió. Es parte de un árbol la raíz, y todo
hijo de una parte.

Una **dirección** es lo que se guarda para volver a encontrar una parte.

Un **dónde** es la fuente y la dirección escritas como un solo texto: es lo que guarda un
ancla. Leer un "dónde" es de Árboles, porque quien emite las direcciones es quien las lee.
Anclaje usa **lugar** y no trae su propio lector.

Un árbol es un árbol de verdad: bajar de una parte a un hijo nunca vuelve a ella.

Una parte **está dentro** de otra si es ella misma, o si es hijo de una que está dentro.

### Qué trae un lenguaje

Cómo se parte un tipo de fuente. No es parte del kernel. Una implementación que deja toda
fuente como una sola parte cumple: es el caso del texto libre.

## Qué necesita de otros

| De quién | Qué necesita | Qué da por cumplido |
|---|---|---|
| Puertos | el texto de la fuente. No lo pide: lo recibe ya leído, como entrada. Quien abre la fuente es quien llama | nada. Ningún invariante de aquí usa uno de Puertos |
| Grafo | nada, con lo decidido hasta hoy. `docs/spec/mecanismos/modulos.md` lo lista. Lo usará cuando se cierre la decisión pendiente sobre la estructura de un documento | nada |
| Cada lenguaje (no es un módulo del kernel) | cómo se parte ese tipo de fuente | que cumpla ARB-1 a ARB-6, ARB-18 y ARB-20. No está dicho dónde se declaran los lenguajes ni si usan sintaxis: analizar de Puertos |

## Invariantes

En `En Lean:` los nombres son de `Arboles.lean`. El contrato es `ModuloArboles.Cumple`. Todos
hablan de árboles que salieron de leer una fuente.

### De cada operación

- **ARB-1.** Para toda fuente, escribir el árbol que leer entrega da la misma fuente, byte a byte.
  - Cómo se comprobaría: **por propiedad**. Se generan fuentes, se leen, se escriben y se comparan los bytes.
  - En Lean: ley `ModuloArboles.Cumple.ida_y_vuelta`, `Arboles.lean`.
- **ARB-2.** Para toda fuente, el contenido de la raíz es la fuente entera, y su contexto no tiene nada antes ni después.
  - Cómo se comprobaría: **por propiedad**.
  - En Lean: leyes `ModuloArboles.Cumple.raiz_entera` y `raiz_sin_contexto`, `Arboles.lean`.
- **ARB-3.** Para toda parte y todo hijo suyo, el contenido del hijo está dentro del contenido de la parte, y el contexto del hijo es el de la parte más lo que rodea al hijo dentro de ella.
  - Cómo se comprobaría: **por propiedad**. Se recorre el árbol y se comprueba en cada hijo.
  - En Lean: ley `ModuloArboles.Cumple.hijo_adentro`, `Arboles.lean`.
- **ARB-4.** Para toda parte, su contenido es el de sus hijos, en su orden, con lo que haya entre ellos.
  - Cómo se comprobaría: **por propiedad**. Se arma el contenido desde los hijos y se compara.
  - En Lean: ley `ModuloArboles.Cumple.en_orden`, `Arboles.lean`.
- **ARB-5.** Para toda parte de un árbol, resolver la dirección que el árbol le da entrega esa parte y ninguna otra.
  - Cómo se comprobaría: **por propiedad**. Se pide la dirección de cada parte y se resuelve.
  - En Lean: ley `ModuloArboles.Cumple.direccion_resuelve`, `Arboles.lean`.
- **ARB-6.** Para toda dirección, todo lo que resolver entrega es parte de ese árbol.
  - Cómo se comprobaría: **por propiedad**. Se generan direcciones, también las que el árbol no dio.
  - En Lean: ley `ModuloArboles.Cumple.resolver_da_partes`, `Arboles.lean`.
- **ARB-7.** Para toda parte, la fuente es lo de antes, el contenido de la parte y lo de después.
  - Cómo se comprobaría: **por propiedad**. Se juntan contexto y contenido y se compara con la fuente. Sale de ARB-2 y ARB-3.
  - En Lean: teorema `ModuloArboles.en_su_lugar`, `Arboles.lean`.
- **ARB-8.** Para toda parte y todo contenido nuevo, reemplazar entrega lo de antes, el contenido nuevo y lo de después.
  - Cómo se comprobaría: **por propiedad**. Se reemplaza y se compara con contexto y contenido nuevo.
  - En Lean: por la forma de la operación. Reemplazar está definido así a partir del contexto (`ModuloArboles.reemplazar`); no es una operación que la implementación escriba aparte. Eso no dice nada de un motor real.
- **ARB-9.** Para toda parte, reemplazarla por el contenido que ya tenía entrega la misma fuente.
  - Cómo se comprobaría: **por propiedad**. Sale de ARB-7 y ARB-8.
  - En Lean: teorema `ModuloArboles.reemplazar_lo_mismo`, `Arboles.lean`.
- **ARB-10.** Para toda fuente y todo contenido nuevo, reemplazar la raíz entrega el contenido nuevo y nada más.
  - Cómo se comprobaría: **por propiedad**. Sale de ARB-2 y ARB-8.
  - En Lean: teorema `ModuloArboles.reemplazar_raiz`, `Arboles.lean`.
- **ARB-11.** Para dos fuentes distintas, leer entrega dos árboles distintos.
  - Cómo se comprobaría: **por propiedad**. Sale de ARB-1.
  - En Lean: teorema `ModuloArboles.leer_distingue`, `Arboles.lean`.
- **ARB-12.** Para dos partes distintas de un árbol, sus direcciones son distintas.
  - Cómo se comprobaría: **por propiedad**. Se comparan las direcciones de todas las partes. Sale de ARB-5.
  - En Lean: teorema `ModuloArboles.direcciones_distintas`, `Arboles.lean`.
- **ARB-13.** Para toda parte y toda otra que está dentro de ella, la de adentro es parte del árbol y su contenido está dentro del contenido de la de afuera.
  - Cómo se comprobaría: **por propiedad**. Sale de ARB-3.
  - En Lean: teoremas `ModuloArboles.dentro_es_parte` y `dentro_contenido`, `Arboles.lean`.
- **ARB-14.** Para todo texto, leer entrega un árbol. Lo que no se puede partir queda como una sola parte con todo el texto.
  - Cómo se comprobaría: **por propiedad**. Se generan textos, también rotos, y se comprueba que leer no falla y que ARB-1 y ARB-2 valen.
  - En Lean: por la forma de la operación. Leer no tiene una respuesta de falla. Eso no dice nada de un motor real.
- **ARB-15.** Para toda dirección que nombra varias partes, resolver las entrega todas. No elige.
  - Cómo se comprobaría: **por propiedad**. Se arma una fuente con una dirección ambigua y se cuenta lo que resolver entrega.
  - En Lean: sin respaldo. Resolver entrega una lista, y por eso puede no elegir. Ninguna ley dice cuáles partes entrega para una dirección que el árbol no dio.
- **ARB-18.** Para toda fuente y toda dirección, escribir el "dónde" y volver a leerlo entrega la misma fuente y la misma dirección.
  - Cómo se comprobaría: **por propiedad**. Se generan fuentes y direcciones, se escribe el "dónde" y se lee de vuelta.
  - En Lean: ley `ModuloArboles.Cumple.donde_ida_y_vuelta`, `Arboles.lean`.
- **ARB-19.** Para toda parte de un árbol, la dirección que Árboles entrega para ella, escrita como "dónde" y vuelta a leer, entrega esa fuente y una dirección que resuelve a esa parte y a ninguna otra.
  - Cómo se comprobaría: **por propiedad**. Se pide la dirección de cada parte, se escribe, se lee y se resuelve. Sale de ARB-5 y ARB-18. Es la ley que faltaba: sin ella un Anclaje podía cumplir sin anclar nunca, con un entorno que no reconocía ninguna dirección.
  - En Lean: teorema `ModuloArboles.donde_resuelve`, `Arboles.lean`.
- **ARB-20.** Para todo árbol, hay una medida que baja de toda parte a cada uno de sus hijos: ninguna parte es descendiente de sí misma y recorrer los hijos termina.
  - Cómo se comprobaría: **por propiedad**. Se recorre el árbol de partes y se comprueba que no se vuelve a una parte ya vista. Que haya una medida para todas las fuentes no se puede con un test.
  - En Lean: ley `ModuloArboles.Cumple.sin_ciclos`, `Arboles.lean`.

### Lo que el módulo no hace nunca

- **ARB-16.** Ninguna operación cambia nada: ni el grafo, ni un archivo. Con el mismo texto, leer entrega el mismo árbol.
  - Cómo se comprobaría: **por comparación**. Se compara el grafo y el disco antes y después de cada operación, y se lee dos veces el mismo texto.
  - En Lean: por la forma de la operación. Las operaciones reciben un texto o un árbol y entregan un valor: no reciben el grafo ni el afuera. Eso no dice nada de un motor real.
- **ARB-17.** Ninguna operación recibe ni entrega un modelo, un documento, un nodo o una huella.
  - Cómo se comprobaría: **no se puede con un test**. Es una condición sobre la forma de la interfaz.
  - En Lean: por la forma de la operación. El contrato no usa ninguna definición del grafo, y entre las operaciones no hay ninguna que resuma.

## Implementaciones que no cumplen

- La que no lee; la que pierde algo al leer; la que al escribir cambia espacios, comentarios u
  orden: ARB-1, ARB-11. Está demostrado que la que no lee no cumple.
- La que entrega partes con contenido inventado: ARB-2.
- La que dice que una parte contiene a otra que está en otro lado, o la ubica en otra copia
  del mismo texto: ARB-3.
- La que entrega los hijos desordenados o repetidos: ARB-4.
- La que da la misma dirección a todas las partes; la que da direcciones que después no
  encuentra: ARB-5, ARB-12. Está demostrado que la que da la misma dirección a dos partes no
  cumple.
- La que resuelve a algo que no es del árbol: ARB-6.
- La que emite "dóndes" que después no sabe leer, o que lee como otra fuente u otra dirección: ARB-18. Está demostrado que la que no sabe leer un "dónde" que escribió no cumple (`ModuloArboles.donde_ilegible_no_cumple`).
- La que da una dirección que al leerla de vuelta no resuelve a su parte: ARB-19.
- La que pone a una parte como hija de sí misma, o de un descendiente suyo: ARB-20. Está demostrado que el árbol cuya raíz es hija de sí misma no cumple (`ModuloArboles.hijo_de_si_mismo_no_cumple`). El concilio mostró que cumplía todo lo demás y que recorrer los hijos no terminaba.

Dos implementaciones muestran que se puede cumplir: el texto sin forma (una sola parte) y un
árbol con partes de verdad (la primera línea y el resto). Las dos cumplen también las leyes nuevas (el "dónde" de ida y vuelta y sin ciclos).

## Decisiones pendientes

- **Cómo queda adentro la estructura de un documento anclado entero** (JP; sin número en
  `docs/spec/lean/README.md`). JP dijo (2026-11-27) que ese documento "vive adentro, como
  nodos ingestados desde el documento", y que se puede "proyectar por el AST estructural que
  tenía originalmente". Para eso qué contiene a qué y en qué orden tiene que estar adentro. Y
  a la vez "un anclaje crea solo un nodo". Hay dos salidas, las dos de JP:
  1. Ingresar un documento entero es una secuencia de operaciones: un anclar por parte y
     después relacionar, con un tipo de estructura que el núcleo no nombra y con autor en
     quien ingresa. Falta decir dónde va el orden.
  2. La estructura va dentro del nodo ("otros nodos llevan solo información estructural",
     `docs/spec/estructuras.md`).

  Mientras tanto el spec no eligió: el árbol es un valor de afuera y no entra al grafo. Afecta
  a ARB-16 y ARB-17, y a qué necesita de Grafo. Con cualquiera de las dos, lo que ARB-3 y
  ARB-4 dicen de los hijos es lo que habría que guardar.
- **11. ¿Qué tan exacta es la proyección original?** Mientras tanto el spec eligió byte a
  byte. Afecta a ARB-1, ARB-7 y ARB-9.

## Abierto

- **Direcciones estables.** `Arboles.lean` define cuándo una dirección aguanta un cambio de la
  fuente (`ModuloArboles.Aguanta`) y qué es tener direcciones estables
  (`ModuloArboles.DireccionesEstables`): cambiar el contenido de una parte no mueve la
  dirección de otra que no la contiene ni está dentro de ella. El contrato no lo exige: es una
  propiedad que cada lenguaje declara. De ella depende E2E-2
  (`docs/spec/modulos/extremo-a-extremo.md`).
- **Cuánto aguanta una dirección.** Si alguien inserta algo antes y la dirección es por
  posición, la dirección pasa a nombrar otra cosa. Es de cada lenguaje, no del kernel.
- **Qué pasa con las direcciones después de reemplazar.** No se promete que, al leer de nuevo
  el texto cambiado, la misma dirección nombre la parte cambiada.
- **La huella.** `docs/spec/mecanismos/modulos.md` la pone en Árboles. Aquí es de Anclaje.
- **"Además puede llevar otro significado"** (`docs/spec/mecanismos/modulos.md`): aquí solo
  se habla de estructura.
- **Qué texto es un "dónde".** `lugar` lee lo que `donde` escribió (ARB-18). No se dice qué pasa con un texto que Árboles no escribió: puede dar nada o dar una fuente y una dirección.
- **Estar dentro** está en la tabla como operación. En el modelo es una definición sobre los
  hijos, no una operación que la implementación entregue.
- **Operaciones sobre un árbol que no salió de leer.** Todos los invariantes hablan de árboles
  leídos. No está dicho qué pasa con otro.
- Como referencia de un Árboles ya separado: `kimun/src/kimun/kernel/trees/language.cljc`.
