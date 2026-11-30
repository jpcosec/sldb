# Módulo Proyección

Estado: borrador, sin aprobar. Fecha: 2026-11-30. Es el spec del módulo, no del código de hoy.
Una forma de comprobarlo está en `docs/spec/lean/SldbSpec/Modulos/Proyeccion.lean`.

## Qué hace

Saca nodos hacia afuera con reglas dichas, y escribe un cambio sobre la versión que se vio.

## Qué no hace

- No decide si un cambio se permite. Eso es proponer, comprobar y escribir, y está fuera de
  este módulo.
- No escribe en el grafo ni en el disco. Entrega qué texto escribir en qué fuente y la
  operación que Grafo aplica.
- No inventa reglas de proyección. Proyecta con la proyección que le dan.
- No reconoce partes por su cuenta. Usa la dirección del ancla, como Anclaje.
- No resuelve un choque. Lo muestra.

## Entradas y salidas

| Operación | Recibe | Entrega | Qué cambia |
|---|---|---|---|
| proyectar | una proyección, el grafo | lo que la proyección saca | nada |
| decir qué conserva | una proyección, el grafo | la parte del grafo que la proyección promete no perder, y cuánto pierde | nada |
| sacar | el grafo, un nodo | el contenido que se vio de su parte; o nada, si el nodo no tiene ancla | nada |
| editar | el afuera, el grafo, autor, nodo, contenido nuevo | escribir, choque, o no se pudo | nada. No escribe la fuente ni aplica la operación: las entrega |

### Una proyección

Dice con qué reglas saca, con qué reglas se vuelve a leer lo que sacó, qué conserva y cuánto
pierde. Es **comprobable** si lo que dice conservar se recupera leyendo solo el texto que
salió.

### Lo que editar contesta

- **Escribir**: la fuente, su texto entero nuevo, y un anclar de nuevo con el autor de la
  edición y motivo "edición".
- **Choque**: lo que se quería escribir y lo que hay ahora en la parte, o que la parte ya no
  está.
- **No se pudo**: el nodo no tiene ancla, no se pudo mirar afuera, o no se conoce la regla
  del ancla.

### Cómo decide editar

Lee la fuente de ahora y busca la parte por la dirección del ancla vigente, igual que Anclaje.
Compara el contenido exacto de la parte con el que el ancla vio. Compara el contenido exacto
y no lo que la regla observa: si otro solo reformateó la parte, también es choque, porque
escribir encima borraría su cambio en silencio.

La base de la fusión es lo que el ancla vio. Lo mío es el contenido nuevo. Lo suyo es lo que
hay ahora.

## Qué necesita de otros

| De quién | Qué necesita | Qué da por cumplido |
|---|---|---|
| Árboles | leer la fuente de ahora, el contenido de la parte, el contexto y reemplazar una parte | ARB-7, para PRO-11 y PRO-12. Los demás invariantes de aquí valen sobre cualquier Árboles |
| Anclaje | buscar la parte de un ancla | nada de sus tres operaciones. Usa la misma búsqueda ("Cómo se busca una parte" en `docs/spec/modulos/anclaje.md`), que Anclaje no entrega como operación |
| Grafo | el ancla vigente de un nodo, y la operación anclar de nuevo | GRA-13, para PRO-13 |
| Puertos | abrir la fuente y escribirla: disco: leer y disco: escribir. `docs/spec/mecanismos/modulos.md` no lo lista, pero dice que Proyección habla con el disco | no está dicho. El afuera llega ya abierto, como en Anclaje, y escribir lo hace quien llama |
| No está dicho de quién | las reglas de lectura, la función de resumen y cómo se lee un "dónde". Lo mismo que Anclaje | nada |
| Quien llama | la proyección, con sus reglas | que sea comprobable, para PRO-2. No está dicho de qué módulo son las proyecciones |
| Quien llama | escribir el texto en la fuente y aplicar en Grafo el anclar de nuevo | no está dicho qué módulo lo hace, ni que las dos cosas se hagan juntas |
| El spec general | `fusionar` (nivel 2, editar), para comparar | nada: es una definición |

## Invariantes

En `En Lean:` los nombres son de `Proyeccion.lean`. El contrato es `ModuloProyeccion.Cumple`.
Usa lo general de `docs/spec/lean/SldbSpec/P2_Proyeccion.lean` y
`docs/spec/lean/SldbSpec/Nivel2_Edicion.lean`.

### De cada operación

Proyectar y sacar:

- **PRO-1.** Para toda proyección y todo grafo, proyectar entrega lo que la proyección dice que saca, sin poner ni quitar nada.
  - Cómo se comprobaría: **por comparación**. Se aplica la proyección directamente y se compara con lo que el módulo entrega.
  - En Lean: ley `ModuloProyeccion.Cumple.proyecta_lo_dicho`, `Proyeccion.lean`.
- **PRO-2.** Para toda proyección comprobable y todo grafo, leer lo que proyectar entrega recupera lo que la proyección dijo que conservaba.
  - Cómo se comprobaría: **por propiedad**. Se proyecta, se lee de vuelta solo el texto y se compara con lo conservado. Sale de PRO-1.
  - En Lean: teorema `ModuloProyeccion.proyectado_se_recupera`, `Proyeccion.lean`.
- **PRO-3.** Para todo grafo y todo nodo, sacar entrega el contenido que guardó su ancla vigente, o nada si no tiene ancla.
  - Cómo se comprobaría: **por propiedad**. Se ancla una parte y se saca el nodo.
  - En Lean: ley `ModuloProyeccion.Cumple.saca_lo_visto`, `Proyeccion.lean`.
- **PRO-4.** Para todo documento anclado como una sola parte, sacar su nodo entrega el documento tal como estaba, texto igual a texto.
  - Cómo se comprobaría: **por propiedad**. Se generan documentos, se anclan enteros y se sacan. Sale de PRO-3 y depende de GRA-12.
  - En Lean: teorema `ModuloProyeccion.originalDeUnaParte_devuelve`, `Proyeccion.lean`.

Editar:

- **PRO-5.** Para todo nodo sin ancla, editar contesta "no se pudo".
  - Cómo se comprobaría: **por propiedad**.
  - En Lean: ley `ModuloProyeccion.Cumple.sin_ancla`, `Proyeccion.lean`.
- **PRO-6.** Para todo nodo anclado cuya parte dice hoy exactamente lo que el ancla vio, y cuya regla se conoce, editar contesta escribir: la fuente, el texto de la fuente de ahora con solo esa parte cambiada, y un anclar de nuevo del mismo nodo, en el mismo dónde, con la misma regla, el contenido nuevo, su huella, el autor de la edición y motivo "edición".
  - Cómo se comprobaría: **por propiedad**. Se ancla una parte, se cambia la fuente en otra parte y se revisan los bytes que editar entrega y la operación.
  - En Lean: ley `ModuloProyeccion.Cumple.escribe_sobre_lo_visto`, `Proyeccion.lean`.
- **PRO-7.** Para todo nodo anclado cuya parte dice hoy otra cosa que lo que el ancla vio, aunque solo cambie el formato, editar contesta choque, con lo que se quería escribir y lo que hay ahora.
  - Cómo se comprobaría: **por propiedad**. Se cambia la misma parte por otro lado, y aparte solo su formato.
  - En Lean: ley `ModuloProyeccion.Cumple.choca_si_cambio`, `Proyeccion.lean`.
- **PRO-8.** Para todo nodo anclado cuya parte ya no está, editar contesta choque, con lo que se quería escribir y sin nada de ahora.
  - Cómo se comprobaría: **por propiedad**. Se borra la parte, y aparte la fuente.
  - En Lean: ley `ModuloProyeccion.Cumple.choca_si_falta`, `Proyeccion.lean`.
- **PRO-9.** Para todo nodo anclado cuya parte no se pudo buscar, editar contesta "no se pudo".
  - Cómo se comprobaría: **por propiedad**. Se deja la fuente ilegible, y aparte la dirección ambigua.
  - En Lean: ley `ModuloProyeccion.Cumple.no_escribe_a_ciegas`, `Proyeccion.lean`.
- **PRO-10.** Para todo nodo anclado cuya parte dice lo que el ancla vio y cuya regla no se conoce, editar contesta "no se pudo".
  - Cómo se comprobaría: **por propiedad**.
  - En Lean: ley `ModuloProyeccion.Cumple.sin_regla`, `Proyeccion.lean`.
- **PRO-11.** Cuando editar contesta escribir, el texto es lo que hay hoy en la fuente antes de la parte, el contenido nuevo, y lo que hay hoy después. No lo que había al anclar.
  - Cómo se comprobaría: **por propiedad**. Se cambia otra parte de la fuente después de anclar y se comprueba que ese cambio sigue en lo que editar entrega. Sale de PRO-6 y depende de ARB-7.
  - En Lean: teorema `ModuloProyeccion.editar_conserva_lo_ajeno`, `Proyeccion.lean`.
- **PRO-12.** Editar con el mismo contenido que el ancla vio entrega la fuente tal como está hoy.
  - Cómo se comprobaría: **por propiedad**. Sale de PRO-6 y depende de ARB-7.
  - En Lean: teorema `ModuloProyeccion.editar_lo_mismo_no_toca`, `Proyeccion.lean`.
- **PRO-13.** Después de aplicar en Grafo el anclar de nuevo que editar entrega, con un autor que no es un cálculo, los nodos son los mismos, el ancla vigente del nodo guarda el contenido nuevo y queda declarado quién editó, con motivo "edición".
  - Cómo se comprobaría: **por propiedad**. Se edita, se aplica y se mira el grafo. Depende de GRA-13.
  - En Lean: teorema `ModuloProyeccion.editar_reancla`, `Proyeccion.lean`.
- **PRO-14.** Para toda edición, donde `fusionar` muestra un choque, editar contesta choque; y donde editar contesta escribir, `fusionar` deja lo mío.
  - Cómo se comprobaría: **por comparación**. Se corre `fusionar` con la base del ancla, lo mío y lo de ahora, y se compara con lo que editar contesta.
  - En Lean: teoremas `ModuloProyeccion.choque_de_fusion_es_choque` y `escribir_es_lo_de_fusion`, `Proyeccion.lean`.
- **PRO-15.** Para todo "dónde", la parte que editar encuentra es la que la búsqueda de Anclaje ve: la misma fuente de ahora, la misma dirección, el mismo contenido.
  - Cómo se comprobaría: **por propiedad**. Sobre el mismo afuera, lo que editar muestra en un choque es lo que comprobar de Anclaje compara.
  - En Lean: teoremas `ubicar_hallar` y `ubicar_lee`, `Proyeccion.lean`.

### Lo que el módulo no hace nunca

- **PRO-16.** Ninguna operación cambia nada: ni el grafo, ni una fuente.
  - Cómo se comprobaría: **por comparación**. Se compara el grafo y las fuentes antes y después de cada operación, también cuando editar contesta escribir.
  - En Lean: por la forma de la operación. Las cuatro reciben el grafo o el afuera y entregan un valor: no devuelven un grafo ni un afuera. Eso no dice nada de un motor real.
- **PRO-17.** Cuando editar contesta choque o "no se pudo", no entrega ningún texto que escribir ni ninguna operación de Grafo.
  - Cómo se comprobaría: **por propiedad**. Se revisa lo que editar entrega en cada choque.
  - En Lean: por la forma de la operación. Esas dos respuestas no tienen dónde llevar un texto de fuente ni una operación. Eso no dice nada de un motor real.

"No inventa reglas de proyección" es PRO-1. "No reconoce partes por su cuenta" es PRO-15.

## Implementaciones que no cumplen

- La que tira el texto; la que lo arregla por su cuenta: PRO-1, PRO-2. Está demostrado que
  tirar el texto no cumple.
- La que devuelve otra cosa que lo que entró: PRO-3, PRO-4.
- La que escribe en algún lado un nodo que no está atado a nada: PRO-5.
- La que no escribe nunca: PRO-6. Está demostrado.
- La que escribe sobre la versión vieja de la fuente y pisa lo ajeno: PRO-6, PRO-11. Está
  demostrado.
- La que deja el nodo sin anclar de nuevo: PRO-6, PRO-13.
- La que pisa lo que otro escribió en la misma parte: PRO-7. Está demostrado.
- La que crea la parte de nuevo en silencio: PRO-8.
- La que escribe a ciegas: PRO-9.
- La que ancla de nuevo con una huella inventada: PRO-10.

## Decisiones pendientes

Los números son los de `docs/spec/lean/README.md`.

- **Cómo queda adentro la estructura de un documento anclado entero** (JP; sin número). Las
  dos salidas están en `docs/spec/modulos/arboles.md`. Mientras tanto el spec no eligió. Sin
  eso no se puede comprobar "se lo recupera entero o por secciones" para un documento con
  partes. Afecta a PRO-4, que solo vale para un documento anclado como una sola parte.
- **11. ¿Qué tan exacta es la proyección original?** El spec eligió byte a byte. Afecta a
  PRO-4, PRO-6, PRO-7, PRO-11 y PRO-12.
- **9. ¿Dos ediciones iguales sobre la misma parte chocan?** En `fusionar`, no. En editar, sí.
  Afecta a PRO-7 y PRO-14.
- **Editar es más duro que `fusionar` en dos casos** (sin número). Si lo de afuera cambió y mi
  edición no cambia nada, `fusionar` deja lo del otro y editar choca. Si los dos dejamos lo
  mismo, `fusionar` no choca y editar sí. El spec eligió la regla "si no es lo que se vio,
  choque". Afecta a PRO-7 y PRO-14.
- **23. ¿Cuál es la unidad de pérdida de una proyección?** Sin elegir. Afecta a decir qué
  conserva, que no tiene invariante.

## Abierto

- **Decir qué conserva no tiene ningún invariante.** Está en la tabla. Ni el texto anterior
  de esta página ni el contrato dicen qué se cumple de lo que entrega. En el modelo no es una
  operación del módulo: es un dato de la proyección.
- **Partes que otro insertó, borró o cambió de orden.** `fusionar` supone las mismas claves en
  las tres versiones. Aquí la clave es una sola, la dirección del ancla. Si otro insertó algo
  antes y la dirección es por posición, editar ve otra cosa en ese lugar y choca.
- **El anclar de nuevo guarda lo que se escribió, no lo que se volvió a leer.** Si al leer de
  nuevo la dirección nombra otra cosa, lo dirá el próximo comprobar.
- **Que el archivo y el grafo cambien juntos.** Editar entrega las dos cosas. No promete que
  las dos se apliquen.
- **Cómo se resuelve un choque.**
- **Una proyección a texto que conserve todo el grafo.** El único ejemplo es la identidad.
- **Editar por una proyección con pérdida.** El spec general lo permite; este módulo solo
  edita por la parte anclada.
- **"No se pudo" no dice por qué.** Sin ancla, sin poder mirar y sin regla dan la misma
  respuesta.
- Como referencia de un módulo ya separado: `kimun/src/kimun/kernel/projection/write.cljc` y
  `kimun/src/kimun/kernel/projection/merge.cljc`, que fusionan por líneas.
