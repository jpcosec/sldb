# Módulo Árboles

Estado: borrador, sin aprobar. Fecha: 2026-11-30. Es el spec del módulo, no del código de hoy.
Su contrato en Lean está en `docs/spec/lean/SldbSpec/Modulos/Arboles.lean`.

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
  no toca el kernel. El contrato es lo que todo lenguaje cumple.
- No falla al leer. Lo que no se puede partir queda como una sola parte con todo el texto.

## De quién depende

- Puertos: de ahí viene el texto de la fuente. Las operaciones de este módulo lo reciben como
  entrada.
- Grafo: `docs/spec/mecanismos/modulos.md` lo lista. Con lo decidido hasta hoy el contrato no
  usa nada de Grafo. Lo usará cuando se cierre la decisión pendiente de más abajo.

## Qué entrega

| Operación | Entrada | Salida |
|---|---|---|
| leer | el texto de una fuente | su árbol. Nunca falla |
| escribir | un árbol | el texto |
| la raíz | un árbol | la parte que es la fuente entera |
| los hijos | un árbol, una parte | las partes que contiene, en orden |
| el contenido | un árbol, una parte | el texto exacto de la parte, con lo que tenga adentro |
| el contexto | un árbol, una parte | lo que hay en la fuente antes y después de la parte |
| la dirección | un árbol, una parte | cómo encontrar esa parte |
| resolver | un árbol, una dirección | las partes que la dirección nombra: ninguna, una o varias |
| reemplazar | un árbol, una parte, un contenido nuevo | el texto de la fuente con solo esa parte cambiada |
| estar dentro | un árbol, dos partes | si la segunda está dentro de la primera |

Una parte solo vale dentro del árbol del que salió. Lo que se guarda para volver a
encontrarla es la dirección.

Si una dirección nombra varias partes, resolver las entrega todas. No elige.

## Qué garantiza

Demostrado en el Lean a partir del contrato:

- Toda parte está en su lugar: la fuente es lo de antes, la parte y lo de después.
- Reemplazar una parte por el contenido que ya tenía da la misma fuente.
- Reemplazar la raíz es cambiar la fuente entera.
- Leer no confunde dos fuentes distintas.
- Dos partes distintas de un árbol tienen direcciones distintas.
- El contenido de lo que está dentro de una parte está dentro del contenido de esa parte.

Dos implementaciones muestran que el contrato se puede cumplir: el texto sin forma (una sola
parte) y un árbol con partes de verdad (la primera línea y el resto).

## El contrato

Una implementación cumple si, para toda fuente:

1. Escribir lo leído da la misma fuente, byte a byte.
2. El contenido de la raíz es la fuente entera, y no tiene nada antes ni después.
3. El contenido de un hijo está dentro del contenido de su padre, y su lugar en la fuente es
   ese.
4. El contenido de una parte es el de sus hijos, en su orden, con lo que haya entre ellos.
5. La dirección que el árbol da a una parte nombra esa parte y ninguna otra.
6. Resolver solo entrega partes del árbol.

Qué implementación tramposa descarta cada ley:

| Ley | Descarta |
|---|---|
| 1 | la que no lee; la que pierde algo al leer; la que al escribir cambia espacios, comentarios u orden |
| 2 | la que entrega partes con contenido inventado |
| 3 | la que dice que una parte contiene a otra que está en otro lado, o la ubica en otra copia del mismo texto |
| 4 | la que entrega los hijos desordenados o repetidos |
| 5 | la que da la misma dirección a todas las partes; la que da direcciones que después no encuentra |
| 6 | la que resuelve a algo que no es del árbol |

El contrato no obliga a partir. Una implementación que deja toda fuente como una sola parte
cumple: es el caso del texto libre. Qué partes tiene un tipo de fuente lo dice su lenguaje.

Así se prueba una implementación: se le dan fuentes, se comparan los bytes de vuelta, y para
cada parte se comprueba que contexto y contenido arman la fuente.

## Abierto

- **Decisión pendiente (JP): cómo queda adentro la estructura de un documento anclado
  entero.** JP dijo (2026-11-27) que ese documento "vive adentro, como nodos ingestados desde
  el documento", y que se puede "proyectar por el AST estructural que tenía originalmente".
  Para eso qué contiene a qué y en qué orden tiene que estar adentro. Y a la vez "un anclaje
  crea solo un nodo". Hay dos salidas, las dos de JP, y no se eligió:
  1. Ingresar un documento entero es una secuencia de operaciones: un anclar por parte y
     después relacionar, con un tipo de estructura que el núcleo no nombra y con autor en
     quien ingresa. Falta decir dónde va el orden.
  2. La estructura va dentro del nodo ("otros nodos llevan solo información estructural",
     `docs/spec/estructuras.md`).
- **Decisión pendiente 11 de `docs/spec/lean/README.md`:** qué tan exacta es la escritura de
  vuelta. Este contrato está escrito byte a byte. En el Lean una fuente es un texto, que hace
  de los bytes.
- **Cuánto aguanta una dirección.** Si alguien inserta algo antes y la dirección es por
  posición, la dirección pasa a nombrar otra cosa. Es de cada lenguaje, no del kernel.
- **Qué pasa con las direcciones después de reemplazar.** El contrato no promete que, al leer
  de nuevo el texto cambiado, la misma dirección nombre la parte cambiada.
- **La huella.** `docs/spec/mecanismos/modulos.md` la pone en Árboles. Aquí es de Anclaje.
- **"Además puede llevar otro significado"** (`docs/spec/mecanismos/modulos.md`): el contrato
  solo habla de estructura.
- Como referencia de un Árboles ya separado: `kimun/src/kimun/kernel/trees/language.cljc`.
