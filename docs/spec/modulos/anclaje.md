# Módulo Anclaje

Estado: borrador, sin aprobar. Fecha: 2026-11-30. Es el spec del módulo, no del código de hoy.
Su contrato en Lean está en `docs/spec/lean/SldbSpec/Modulos/Anclaje.lean`.

## Qué hace

Ata un nodo a una parte de una fuente, recuerda qué vio y nota que cambió.

Lo que recuerda es un ancla: dónde estaba la parte, su contenido exacto, su huella, y con qué
regla se leyó.

## Qué no hace

- No decide qué significa un cambio ni a quién afecta. Eso es de Sostén.
- No escribe en el grafo. Mira afuera y entrega la operación que Grafo aplica.
- No busca la parte en otro lado. Si la dirección ya no la nombra, lo dice y nada más. La
  reconexión es consecuencia de un anclaje nuevo (JP, 2026-11-27).
- No crea relaciones. Anclar una parte que contiene otras da un nodo, el de la parte marcada.
  Una parte de adentro es nodo solo si alguien la marca también. Si una está dentro de otra lo
  contesta Árboles; quien quiera esa relación en el grafo la declara.
- No parte fuentes ni abre archivos.

## De quién depende

- Árboles: leer la fuente, resolver la dirección, el contenido exacto de la parte.
- Grafo: las operaciones anclar, notar un cambio y anclar de nuevo, y el ancla vigente.
- Puertos: abrir una fuente, y la función de resumen con que se hace la huella.

Además recibe dos cosas que el spec todavía no dice de quién son: cómo se lee el "dónde" de un
ancla (qué fuente y qué dirección) y qué reglas de lectura hay.

## Qué entrega

| Operación | Entrada | Salida |
|---|---|---|
| anclar | el afuera, autor, dónde, regla | la operación anclar de Grafo, con el contenido y la huella de lo que hay. Nada si no hay parte o no se conoce la regla |
| comprobar | el afuera, un ancla | igual, cambió (con la huella de ahora), desapareció, o no se pudo mirar |
| anclar de nuevo | el afuera, autor, nodo, dónde, regla, motivo | la operación anclar de nuevo de Grafo, con lo que hay ahora. Nada si no hay parte o no se conoce la regla |

Lo comprobado se vuelve operación de Grafo así: "cambió" y "desapareció" dan un notar cambio;
"igual" y "no se pudo mirar" no dan nada.

**Cómo se reconoce una parte.** Por la dirección que guardó el ancla, y por nada más. Se abre
la fuente de ahora, se lee como árbol y se resuelve la dirección. Si da una parte, es esa,
cambiada o no. Si no da ninguna, o la fuente no está, desapareció. Si da varias, no se pudo
mirar: no se elige.

**La huella.** Es el resumen de lo que la regla observa en el contenido. La misma parte con la
misma regla da la misma huella. Dos reglas distintas pueden dar dos huellas. Con esto el
contrato fija la decisión pendiente 14 de `docs/spec/lean/README.md`.

**La regla de lectura.** Dice qué se observa de un contenido. Ahí se decide qué cuenta como
cambio. Si reformatear una función es un cambio lo decide la regla con que se ancló.

## Qué garantiza

Demostrado en el Lean a partir del contrato:

- "No se pudo mirar" es exactamente el resto: no se pudo buscar la parte, o está y no se conoce
  la regla.
- Lo recién anclado no cambió: comprobarlo contra el mismo afuera contesta "igual".
- Anclar, aplicado al grafo, crea un nodo y ninguna relación; su ancla guarda lo que había
  afuera.
- Si la huella de ahora es distinta de la que el ancla guardó, comprobar contesta "cambió".
- La misma parte reformateada: con una regla que no mira el formato, "igual"; con una que lo
  mira, "cambió".
- Un cambio o una desaparición comprobados quedan en el grafo como hecho observado sobre ese
  nodo.

## El contrato

Una implementación cumple si:

1. Anclar guarda el contenido exacto de la parte y la huella de lo que la regla observa.
2. Sin parte o sin regla, anclar no entrega nada.
3. Comprobar contesta "igual" justo cuando la parte está y la regla observa lo mismo que en el
   contenido que el ancla guardó.
4. Contesta "cambió" justo cuando la parte está y la regla observa otra cosa. La huella que
   trae es la de lo de ahora.
5. Contesta "desapareció" justo cuando la fuente no está o la dirección no nombra nada.
6. Anclar de nuevo guarda lo que hay ahora, igual que anclar, y lleva el motivo.
7. Sin parte o sin regla, anclar de nuevo no entrega nada.

Comprobar es exacto respecto de la regla. La huella es un atajo en un solo sentido: huellas
distintas, observado distinto. Dos huellas iguales no prueban que nada cambió.

Qué implementación tramposa descarta cada ley:

| Ley | Descarta |
|---|---|
| 1 | la que ancla sin leer; la que guarda el lugar y no lo visto; la que inventa la huella |
| 2 | la que crea un nodo atado a nada |
| 3 | la que nunca nota nada; la que compara solo huellas (con un resumen constante contesta siempre "igual") |
| 4 | la que avisa cambios que no hay; la que trae una huella que no es la de ahora |
| 5 | la que confunde "no está" con "no pude mirar" |
| 6 | la que al anclar de nuevo guarda lo viejo, o pierde el motivo |
| 7 | la que ancla de nuevo a ciegas |

Tres de estos casos están demostrados como teoremas: anclar sin leer, contestar siempre
"igual", y comparar solo huellas con un resumen constante.

Así se prueba una implementación: se arma un afuera, se ancla, se cambia el afuera de las
formas que importan (otro contenido, solo formato, borrar la parte, borrar la fuente, fuente
ilegible) y se compara lo que comprobar contesta.

## Abierto

- **Candidatos.** Si la dirección ya no nombra la parte, se podría ofrecer partes de otra
  dirección con la misma huella. Si se agrega, entran como hechos propuestos y nunca
  reconectan. No está en el contrato. Así lo hace
  `kimun/src/kimun/kernel/anchoring/marks.cljc`.
- **Un cambio con la misma huella no queda dicho en el grafo.** Comprobar lo ve, porque compara
  lo observado. Pero la operación notar cambio de Grafo decide por la huella, y si la huella
  nueva es la del ancla no deja nada. Hay que resolverlo en Grafo, junto con la decisión
  pendiente 14.
- **Decisión pendiente 15:** si lo de afuera vuelve a lo que se vio, comprobar contesta
  "igual" y no sale ninguna operación. El cambio notado antes sigue dicho. No se resolvió.
- **Decisión pendiente 4:** quién firma lo que nota un sensor. Aquí el autor lo pone quien pide
  comprobar.
- **Releer y reapuntar.** En kimun son dos cosas: releer es una observación nueva de la misma
  unidad, reapuntar se declara. Aquí es una sola operación, anclar de nuevo, como en el modelo.
- **De quién son las reglas de lectura y la forma de escribir un "dónde".**
- **Cuánto aguanta una dirección.** Si alguien inserta algo antes y la dirección es por
  posición, el sensor dirá "cambió". Es de cada lenguaje.
- **Un ancla a algo que no es un archivo**, como el resultado de ejecutar algo:
  `docs/spec/abiertos/hooks.md`.
- **Juntar** varios anclajes que dicen lo mismo no es de este módulo.
- `docs/architecture/anchoring.md` y `docs/architecture/code-anchoring.md` describen el
  anclaje de hoy. Este spec no los sigue.
