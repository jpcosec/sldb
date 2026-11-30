# Módulo Anclaje

Estado: borrador, sin aprobar. Fecha: 2026-11-30. Es el spec del módulo, no del código de hoy.
Una forma de comprobarlo está en `docs/spec/lean/SldbSpec/Modulos/Anclaje.lean`.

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

## Entradas y salidas

| Operación | Recibe | Entrega | Qué cambia |
|---|---|---|---|
| anclar | el afuera, autor, dónde, regla | la operación anclar de Grafo, con el contenido y la huella de lo que hay; o nada, si no hay parte, no se pudo mirar o no se conoce la regla | nada. No aplica la operación: la entrega |
| comprobar | el afuera, un ancla | igual; cambió (con la huella de ahora); desapareció; o no se pudo mirar | nada |
| anclar de nuevo | el afuera, autor, nodo, dónde, regla, motivo | la operación anclar de nuevo de Grafo, con lo que hay ahora y el motivo; o nada, si no hay parte, no se pudo mirar o no se conoce la regla | nada. No aplica la operación: la entrega |

### El afuera

Qué hay en cada fuente en este momento. Para cada fuente: su texto, "no está", o "no se pudo
abrir".

### Cómo se busca una parte

Por la dirección que guardó el ancla, y por nada más. Se abre la fuente de ahora, se lee como
árbol y se resuelve la dirección. El resultado es uno de tres:

- **una parte**, con su contenido exacto: la dirección nombra una sola;
- **ninguna**: la fuente no está, o la dirección no nombra nada;
- **no se pudo**: no se pudo abrir la fuente, no se entiende el "dónde", o la dirección nombra
  más de una parte. No se elige.

### La huella y la regla de lectura

La **regla de lectura** dice qué se observa de un contenido. Ahí se decide qué cuenta como
cambio. Si reformatear una función es un cambio lo decide la regla con que se ancló.

La **huella** es el resumen de lo que la regla observa en el contenido. Dos reglas distintas
pueden dar dos huellas.

Comprobar compara lo que la regla observa, no las huellas. La huella es un atajo en un solo
sentido: huellas distintas, observado distinto. Dos huellas iguales no prueban que nada
cambió.

### Lo comprobado como operación de Grafo

"Cambió" y "desapareció" dan un notar un cambio sobre el nodo del ancla. "Igual" y "no se
pudo mirar" no dan nada.

## Qué necesita de otros

| De quién | Qué necesita | Qué da por cumplido |
|---|---|---|
| Árboles | leer la fuente, resolver la dirección, el contenido exacto de la parte | nada. Ningún invariante de aquí usa uno de Árboles como condición: valen sobre cualquier Árboles. `docs/spec/lean/README.md` dice que Anclaje da por cumplido a Árboles |
| Grafo | las operaciones anclar, notar un cambio y anclar de nuevo, y el ancla vigente de un nodo | GRA-12, para ANC-14. La condición de notar un cambio (GRA-7, GRA-8) y GRA-14, para ANC-15 |
| Puertos | abrir una fuente: disco: leer | no está dicho. Aquí el afuera llega ya abierto, con tres respuestas propias (texto, "no está", "no se pudo abrir") que no son las de Puertos. Hay que atarlo |
| Puertos, según el texto anterior de esta página | la función de resumen con que se hace la huella | Puertos dice que no calcula huellas (PUE-34). Ningún módulo declara que la entrega |
| No está dicho de quién | qué reglas de lectura hay, por nombre | nada |
| No está dicho de quién | cómo se lee el "dónde" de un ancla: qué fuente y qué dirección | nada |
| Quien llama | el autor, y aplicar en Grafo la operación que Anclaje entrega | no está dicho qué módulo llama |

## Invariantes

En `En Lean:` los nombres son de `Anclaje.lean`. El contrato es `ModuloAnclaje.Cumple`.
`P3_Identidad.lean` es del spec general y está en `docs/spec/lean/SldbSpec/`.

### De cada operación

Anclar:

- **ANC-1.** Para todo afuera en que el "dónde" da una parte y toda regla conocida, anclar entrega la operación anclar de Grafo con ese autor, ese dónde, el contenido exacto de la parte, la huella de lo que la regla observa en él, y esa regla.
  - Cómo se comprobaría: **por propiedad**. Se arma un afuera con una parte conocida, se ancla y se revisan el contenido y la huella de la operación.
  - En Lean: ley `ModuloAnclaje.Cumple.ancla_lo_visto`, `Anclaje.lean`.
- **ANC-2.** Para todo afuera en que el "dónde" no da una parte, y para toda regla que no se conoce, anclar no entrega nada.
  - Cómo se comprobaría: **por propiedad**. Se ancla sobre una fuente que no está, una dirección que no nombra nada, una ambigua y una regla inventada.
  - En Lean: ley `ModuloAnclaje.Cumple.no_ancla_a_ciegas`, `Anclaje.lean`.

Comprobar:

- **ANC-3.** Para todo afuera y toda ancla, comprobar contesta "igual" si y solo si la parte está, la regla se conoce y la regla observa en la parte lo mismo que en el contenido que el ancla guardó.
  - Cómo se comprobaría: **por propiedad**. Se ancla, se cambia el afuera de las formas que cuentan (otro contenido, solo formato, borrar la parte, borrar la fuente, fuente ilegible) y se revisa lo que comprobar contesta.
  - En Lean: ley `ModuloAnclaje.Cumple.igual_exacto`, `Anclaje.lean`.
- **ANC-4.** Para todo afuera y toda ancla, comprobar contesta "cambió" si y solo si la parte está, la regla se conoce y la regla observa otra cosa. La huella que trae es la de lo de ahora.
  - Cómo se comprobaría: **por propiedad**. Igual que ANC-3.
  - En Lean: ley `ModuloAnclaje.Cumple.cambio_exacto`, `Anclaje.lean`.
- **ANC-5.** Para todo afuera y toda ancla, comprobar contesta "desapareció" si y solo si la fuente no está o la dirección no nombra nada.
  - Cómo se comprobaría: **por propiedad**. Igual que ANC-3.
  - En Lean: ley `ModuloAnclaje.Cumple.desaparecio_exacto`, `Anclaje.lean`.
- **ANC-6.** Para todo afuera y toda ancla, comprobar contesta "no se pudo mirar" si y solo si no se pudo buscar la parte (no se pudo abrir la fuente, no se entiende el "dónde" o la dirección nombra varias), o la parte está y no se conoce la regla.
  - Cómo se comprobaría: **por propiedad**. Igual que ANC-3. Sale de ANC-3, ANC-4 y ANC-5.
  - En Lean: teorema `ModuloAnclaje.noSePudo_exacto`, `Anclaje.lean`.
- **ANC-7.** Para todo afuera en que el "dónde" da una parte y toda regla conocida, comprobar contra ese mismo afuera un ancla que guarda el contenido de esa parte contesta "igual".
  - Cómo se comprobaría: **por propiedad**. Se ancla y se comprueba sin tocar nada. Sale de ANC-3.
  - En Lean: teorema `ModuloAnclaje.recien_anclado_igual`, `Anclaje.lean`.
- **ANC-8.** Para toda ancla que guarda la huella de lo que vio, si la huella de lo de ahora es distinta, comprobar contesta "cambió".
  - Cómo se comprobaría: **por propiedad**. Sale de ANC-4.
  - En Lean: teorema `ModuloAnclaje.huella_distinta_es_cambio`, `Anclaje.lean`.
- **ANC-9.** Para la misma parte cambiada solo de formato, comprobar contesta "igual" con una regla que no mira el formato y "cambió" con una que lo mira.
  - Cómo se comprobaría: **por propiedad**. Se ancla la misma parte con dos reglas, se reformatea y se comprueban las dos. Sale de ANC-3 y ANC-4.
  - En Lean: teorema `ModuloAnclaje.reformatear_lo_decide_la_regla`, `Anclaje.lean`.
- **ANC-10.** Para toda ancla cuya parte ya no está en su dirección, comprobar contesta "desapareció", aunque haya en otra dirección una parte con la misma huella.
  - Cómo se comprobaría: **por propiedad**. Se mueve la parte a otro lugar de la fuente y se comprueba. Sale de ANC-5.
  - En Lean: ley `ModuloAnclaje.Cumple.desaparecio_exacto`, `Anclaje.lean`. La búsqueda mira solo la dirección del ancla (`hallar`).

Anclar de nuevo:

- **ANC-11.** Para todo afuera en que el "dónde" da una parte y toda regla conocida, anclar de nuevo entrega la operación anclar de nuevo de Grafo con ese nodo, el contenido exacto de la parte de ahora, su huella, esa regla y el motivo.
  - Cómo se comprobaría: **por propiedad**. Igual que ANC-1, con el motivo.
  - En Lean: ley `ModuloAnclaje.Cumple.reancla_lo_visto`, `Anclaje.lean`.
- **ANC-12.** Para todo afuera en que el "dónde" no da una parte, y para toda regla que no se conoce, anclar de nuevo no entrega nada.
  - Cómo se comprobaría: **por propiedad**. Igual que ANC-2.
  - En Lean: ley `ModuloAnclaje.Cumple.no_reancla_a_ciegas`, `Anclaje.lean`.

La huella:

- **ANC-13.** Para el mismo contenido y la misma regla, la huella que anclar y anclar de nuevo guardan es la misma.
  - Cómo se comprobaría: **por propiedad**. Se ancla dos veces la misma parte con la misma regla y se comparan las huellas.
  - En Lean: por la forma de la operación. En ANC-1 y ANC-11 la huella es el resumen de lo que la regla observa en el contenido, y nada más entra. Eso no dice nada de un motor real.

Lo que queda en el grafo, si alguien aplica lo que Anclaje entrega:

- **ANC-14.** Después de aplicar en Grafo lo que anclar entrega, con un autor que no es un cálculo, hay un nodo más y ninguna relación más, el ancla de ese nodo guarda el contenido y la huella de lo que había afuera, y comprobarla contra el mismo afuera contesta "igual".
  - Cómo se comprobaría: **por propiedad**. Se ancla una parte que contiene otras, se aplica y se mira el grafo. Depende de GRA-12.
  - En Lean: teorema `ModuloAnclaje.anclar_en_el_grafo`, `Anclaje.lean`.
- **ANC-15.** Para todo nodo anclado, después de aplicar en Grafo lo que sale de un "desapareció", o de un "cambió" cuya huella no es la del ancla vigente, hay un hecho observado sobre ese nodo que dice el cambio.
  - Cómo se comprobaría: **por propiedad**. Se cambia el afuera, se comprueba, se aplica y se busca el hecho. Depende de la condición de notar un cambio en Grafo (GRA-8).
  - En Lean: teorema `ModuloAnclaje.comprobado_queda_dicho`, `Anclaje.lean`.
- **ANC-16.** Para toda comprobación que contesta "igual" o "no se pudo mirar", no sale ninguna operación de Grafo.
  - Cómo se comprobaría: **por propiedad**. Se revisa qué operación sale de cada respuesta.
  - En Lean: ley `Comprobacion.op` (la definición en el modelo), `Anclaje.lean`.

### Lo que el módulo no hace nunca

- **ANC-17.** Ninguna operación cambia nada: ni el grafo, ni una fuente.
  - Cómo se comprobaría: **por comparación**. Se compara el grafo y las fuentes antes y después de anclar, comprobar y anclar de nuevo.
  - En Lean: por la forma de la operación. Las tres reciben el afuera y entregan una respuesta o una operación: no reciben el grafo y no devuelven un afuera. Eso no dice nada de un motor real.

"No busca la parte en otro lado" es ANC-10. "No crea relaciones" es ANC-14.

## Implementaciones que no cumplen

- La que ancla sin leer; la que guarda el lugar y no lo visto; la que inventa la huella:
  ANC-1. Está demostrado que anclar sin leer no cumple.
- La que crea un nodo atado a nada: ANC-2.
- La que nunca nota nada: ANC-3, ANC-5. Está demostrado que contestar siempre "igual" no
  cumple.
- La que compara solo huellas (con un resumen constante contesta siempre "igual"): ANC-3,
  ANC-4. Está demostrado.
- La que avisa cambios que no hay; la que trae una huella que no es la de ahora: ANC-4.
- La que confunde "no está" con "no pude mirar": ANC-5, ANC-6.
- La que al anclar de nuevo guarda lo viejo, o pierde el motivo: ANC-11.
- La que ancla de nuevo a ciegas: ANC-12.

## Decisiones pendientes

Los números son los de `docs/spec/lean/README.md`.

- **14. La huella, ¿es función del contenido y de la regla, o la trae el sensor?** Este módulo
  eligió: es función del contenido y de la regla. En Grafo la trae quien llama. Afecta a
  ANC-1, ANC-8, ANC-11 y ANC-13.
- **15. Si lo de afuera vuelve a lo que se vio, ¿se anula el cambio?** El spec eligió que no:
  comprobar contesta "igual" y no sale ninguna operación. El cambio notado antes sigue dicho.
  Afecta a ANC-3 y ANC-16.
- **4. ¿Un cálculo puede observar?** Aquí el autor lo pone quien pide comprobar, y puede ser
  un cálculo. Afecta a ANC-15.

## Abierto

- **Candidatos.** Si la dirección ya no nombra la parte, se podría ofrecer partes de otra
  dirección con la misma huella. Si se agrega, entran como hechos propuestos y nunca
  reconectan. No está en los invariantes. Así lo hace
  `kimun/src/kimun/kernel/anchoring/marks.cljc`.
- **Un cambio con la misma huella no queda dicho en el grafo.** Comprobar lo ve, porque compara
  lo observado (ANC-4). Pero notar un cambio de Grafo decide por la huella (GRA-8), y si la
  huella nueva es la del ancla no deja nada. Por eso ANC-15 lleva esa condición. Hay que
  resolverlo en Grafo, junto con la decisión pendiente 14.
- **Releer y reapuntar.** En kimun son dos cosas: releer es una observación nueva de la misma
  unidad, reapuntar se declara. Aquí es una sola operación, anclar de nuevo, como en el modelo.
- **De quién son las reglas de lectura, la función de resumen y la forma de escribir un
  "dónde".**
- **Cuánto aguanta una dirección.** Si alguien inserta algo antes y la dirección es por
  posición, el sensor dirá "cambió". Es de cada lenguaje.
- **Un ancla a algo que no es un archivo**, como el resultado de ejecutar algo:
  `docs/spec/abiertos/hooks.md`.
- **Juntar** varios anclajes que dicen lo mismo no es de este módulo.
- **Anclar no dice por qué no entregó nada.** Sin parte, sin poder mirar y sin regla dan la
  misma respuesta. Comprobar sí los distingue.
- **"No se entiende el dónde"** como causa de "no se pudo mirar" está en el modelo. El texto
  anterior de esta página no lo decía.
- `docs/architecture/anchoring.md` y `docs/architecture/code-anchoring.md` describen el
  anclaje de hoy. Este spec no los sigue.
