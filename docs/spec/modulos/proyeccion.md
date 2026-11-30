# Módulo Proyección

Estado: borrador, sin aprobar. Fecha: 2026-11-30. Es el spec del módulo, no del código de hoy.
Una forma de comprobarlo está en `docs/spec/lean/SldbSpec/Modulos/Proyeccion.lean`.

## Qué hace

Saca nodos hacia afuera con reglas dichas, y escribe un cambio sobre la versión que se vio.
Editar aplica lo que decide: si escribe, escribe la fuente en el disco y deja el nodo anclado
de nuevo en el grafo. Las dos cosas cambian juntas o no cambia ninguna.

## Qué no hace

- No decide si un cambio se permite. Eso es proponer, comprobar y escribir, y está fuera de
  este módulo.
- No abre ni escribe archivos por su cuenta. Lo único que sabe del afuera es lo que el puerto
  de disco contesta al leer, y escribe solo por el puerto de disco.
- No promete que una dirección siga nombrando la misma parte después de cambiarle el
  contenido: eso es de cada lenguaje (Árboles). Lo que hace es verificarlo antes de escribir.
- No declara las reglas de lectura ni calcula la huella. Las reglas son contenido declarado y
  la huella es de Anclaje.
- No clasifica lo que informa. Un aviso es un hallazgo sin clase: clasifica quien expone la
  operación.
- No inventa reglas de proyección. Proyecta con la proyección que le dan.
- No reconoce partes por su cuenta. Usa la dirección del ancla, como Anclaje.
- No resuelve un choque. Lo muestra.

## Entradas y salidas

| Operación | Recibe | Entrega | Qué cambia |
|---|---|---|---|
| proyectar | una proyección, el grafo | lo que la proyección saca | nada |
| decir qué conserva | una proyección, el grafo | la parte del grafo que la proyección promete no perder, y cuánto pierde | nada |
| sacar | el estado, un nodo | el contenido que se vio de su parte; o nada, si el nodo no tiene ancla | nada |
| editar | el disco, el estado, autor, nodo, contenido nuevo | el disco, el estado, qué decidió (escribir, choque o nada) y un reporte | el disco y el grafo, si escribe: la fuente queda con el texto entregado, y el nodo queda anclado de nuevo con el contenido nuevo y motivo "edición". Si no escribe, ninguno de los dos |

### Una proyección

Dice con qué reglas saca, con qué reglas se vuelve a leer lo que sacó, qué conserva y cuánto
pierde. Es **comprobable** si lo que dice conservar se recupera leyendo solo el texto que
salió.

### Lo que editar contesta

Una decisión de tres valores, el estado de después y un reporte.

- **Escribir**: la fuente y su texto entero nuevo. El disco queda como lo deja
  `PuertoDisco.escribir` con ese texto. En el estado, el nodo queda anclado de nuevo con el
  autor de la edición y motivo "edición" (lo que deja `Grafo.reanclar`, dicho con
  `ModuloGrafo.Deja`). El reporte dice "se hizo".
- **Choque**: lo que se quería escribir y lo que hay ahora en la parte, o que la parte ya no
  está. No se escribe nada. Es "no se hizo" por el estado de afuera, con su aviso.
- **Nada**: no hay nada que escribir ni que mostrar. El porqué va en el reporte, como "no se
  hizo" con su aviso: el autor es un cálculo, el nodo no tiene ancla, no se pudo mirar afuera,
  no se conoce la regla del ancla, la verificación de antes de escribir no pasa, o el puerto de
disco contesta "no pude" al escribir. Antes esto era una respuesta propia, "no se pudo".

Cuando no escribe, el disco se ve igual y lo que se ve del grafo queda igual. Un reporte (`Reporte`) está bien hecho
si todo aviso dice qué pasó y un "no se hizo" trae al menos un aviso que dice por qué.

Sacar recibe el estado, no un grafo del modelo.

### Cómo decide editar

Si el autor es un cálculo, no edita: es "no se hizo". Si no, lee la fuente de ahora y busca la
parte por la dirección del ancla vigente, igual que Anclaje.
Compara el contenido exacto de la parte con el que el ancla vio. Compara el contenido exacto
y no lo que la regla observa: si otro solo reformateó la parte, también es choque, porque
escribir encima borraría su cambio en silencio.

Antes de escribir, verifica: en el texto que va a escribir, la dirección del ancla nombra una
sola parte y su contenido es el nuevo. Árboles no promete que una dirección siga nombrando la
misma parte después de cambiarle el contenido. Sin esta verificación se podía escribir y que
el próximo comprobar de Anclaje no dijera "igual". Si no pasa, no escribe: es "no se hizo",
con su aviso.

Después escribe por el puerto de disco. Si contesta "listo", el disco queda con el texto y el
nodo se ancla de nuevo. Si contesta "no pude", no se escribió y el grafo no cambia.

La base de la fusión es lo que el ancla vio. Lo mío es el contenido nuevo. Lo suyo es lo que
hay ahora.

## Qué necesita de otros

| De quién | Qué necesita | Qué da por cumplido |
|---|---|---|
| Árboles | leer un texto como árbol, el contenido de la parte, el contexto, reemplazar una parte, y leer un "dónde" (`ModuloArboles.lugar`) | ARB-7, para PRO-11 y PRO-12. Los demás invariantes de aquí valen sobre cualquier Árboles |
| Anclaje | buscar la parte de un ancla | nada de sus tres operaciones. Usa la misma búsqueda ("Cómo se busca una parte" en `docs/spec/modulos/anclaje.md`), que Anclaje no entrega como operación |
| Anclaje | el ancla vigente de un nodo, y lo que deja anclar de nuevo en el grafo | ANC-21, ANC-29 y ANC-37, para PRO-13. ANC-20, para PRO-4 |
| Anclaje | la huella: la función de resumen (`ModuloAnclaje.resumen`), que llega como el parámetro `res` del contrato | nada: es un cálculo puro de Anclaje, no un puerto |
| Grafo | decir qué deja una operación (`ModuloGrafo.Deja`, salvo la identidad, el instante y el orden), y `Grafo.reanclar` | GRA-31, para PRO-6 y PRO-13 |
| Errores y hallazgos | el vocabulario base: el aviso (`Aviso`) y el reporte (`Reporte`, `Reporte.Bien`) | nada: Proyección usa el vocabulario y no define el suyo |
| Puertos | abrir la fuente y escribirla: el puerto de disco (disco: leer y disco: escribir). `docs/spec/mecanismos/modulos.md` no lo lista, pero dice que Proyección habla con el disco | el contrato de `PuertoDisco`: PUE-1 (leer lo que hay), PUE-3 (leer después de escribir entrega lo escrito), PUE-4 (escribir no toca otra fuente) y PUE-5 (una escritura fallida no cambia nada). Los usan PRO-23 y PRO-24 |
| Quien declara las reglas de lectura | qué reglas hay, por nombre (`Entorno.reglas`). Lo mismo que Anclaje | nada. Son contenido declarado. Dónde se declaran está abierto |
| Quien llama | la proyección, con sus reglas | que sea comprobable, para PRO-2. No está dicho de qué módulo son las proyecciones |
| El spec general | `fusionar` (nivel 2, editar), para comparar | nada: es una definición |

## Invariantes

En `En Lean:` los nombres son de `Proyeccion.lean`. El contrato es
`ModuloProyeccion.Cumple Dk G arb e res`: puerto de disco, Grafo, Árboles, las reglas de
lectura y la huella.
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
- **PRO-3.** Para todo estado y todo nodo, sacar entrega el contenido que guardó su ancla vigente, o nada si no tiene ancla.
  - Cómo se comprobaría: **por propiedad**. Se ancla una parte y se saca el nodo.
  - En Lean: ley `ModuloProyeccion.Cumple.saca_lo_visto`, `Proyeccion.lean`.
- **PRO-4.** Para todo documento anclado como una sola parte, sacar su nodo entrega el documento tal como estaba, texto igual a texto.
  - Cómo se comprobaría: **por propiedad**. Se generan documentos, se anclan enteros y se sacan. Sale de PRO-3 y depende de ANC-20.
  - En Lean: teorema `ModuloProyeccion.originalDeUnaParte_devuelve`, `Proyeccion.lean`. Ahora es sobre el modelo (`Grafo.anclar` y `Grafo.anclaVigente`), sin el módulo: antes recibía un grafo del modelo en `sacar`.

Editar:

- **PRO-5.** Para todo nodo sin ancla, editar no escribe: decide "nada", lo que se ve del grafo queda igual y el reporte dice "no se hizo". (Texto anterior: "editar contesta 'no se pudo'". Cambió: "no se pudo" ya no es una respuesta; el porqué va en el reporte.)
  - Cómo se comprobaría: **por propiedad**.
  - En Lean: ley `ModuloProyeccion.Cumple.sin_ancla`, `Proyeccion.lean`.
- **PRO-6.** Para todo nodo anclado cuya parte dice hoy exactamente lo que el ancla vio, cuya regla se conoce, cuyo autor no es un cálculo, para el que la verificación pasa (PRO-22) y cuyo puerto de disco contesta "listo" al escribir, editar contesta escribir: la fuente y el texto de la fuente de ahora con solo esa parte cambiada. Además deja el disco como lo deja el puerto al escribir ese texto, y deja en el grafo el nodo anclado de nuevo, en el mismo dónde, con la misma regla, el contenido nuevo, su huella, el autor de la edición y motivo "edición", y reporta "se hizo". (Texto anterior: "y un anclar de nuevo del mismo nodo …" como parte de lo que se entregaba, sin aplicarlo, sin la condición del autor y sin tocar el disco. Cambió: editar escribe por el puerto de disco, y solo si la verificación pasa y el puerto contesta "listo".)
  - Cómo se comprobaría: **por propiedad**. Se ancla una parte, se cambia la fuente en otra parte y se revisan el disco, los bytes que editar entrega y el ancla que queda en el grafo.
  - En Lean: ley `ModuloProyeccion.Cumple.escribe_sobre_lo_visto`, `Proyeccion.lean`.
- **PRO-7.** Para todo nodo anclado, con un autor que no es un cálculo, cuya parte dice hoy otra cosa que lo que el ancla vio, aunque solo cambie el formato, editar contesta choque, con lo que se quería escribir y lo que hay ahora; lo que se ve del grafo queda igual y el reporte dice "no se hizo".
  - Cómo se comprobaría: **por propiedad**. Se cambia la misma parte por otro lado, y aparte solo su formato.
  - En Lean: ley `ModuloProyeccion.Cumple.choca_si_cambio`, `Proyeccion.lean`.
- **PRO-8.** Para todo nodo anclado, con un autor que no es un cálculo, cuya parte ya no está, editar contesta choque, con lo que se quería escribir y sin nada de ahora; lo que se ve del grafo queda igual y el reporte dice "no se hizo".
  - Cómo se comprobaría: **por propiedad**. Se borra la parte, y aparte la fuente.
  - En Lean: ley `ModuloProyeccion.Cumple.choca_si_falta`, `Proyeccion.lean`.
- **PRO-9.** Para todo nodo anclado, con un autor que no es un cálculo, cuya parte no se pudo buscar, editar no escribe: decide "nada", lo que se ve del grafo queda igual y el reporte dice "no se hizo". (Texto anterior: "editar contesta 'no se pudo'".)
  - Cómo se comprobaría: **por propiedad**. Se deja la fuente ilegible, y aparte la dirección ambigua.
  - En Lean: ley `ModuloProyeccion.Cumple.no_escribe_a_ciegas`, `Proyeccion.lean`.
- **PRO-10.** Para todo nodo anclado, con un autor que no es un cálculo, cuya parte dice lo que el ancla vio y cuya regla no se conoce, editar no escribe: decide "nada", lo que se ve del grafo queda igual y el reporte dice "no se hizo". (Texto anterior: "editar contesta 'no se pudo'".)
  - Cómo se comprobaría: **por propiedad**.
  - En Lean: ley `ModuloProyeccion.Cumple.sin_regla`, `Proyeccion.lean`.
- **PRO-11.** Cuando editar contesta escribir (con un autor que no es un cálculo), el texto es lo que hay hoy en la fuente antes de la parte, el contenido nuevo, y lo que hay hoy después. No lo que había al anclar.
  - Cómo se comprobaría: **por propiedad**. Se cambia otra parte de la fuente después de anclar y se comprueba que ese cambio sigue en lo que editar entrega. Sale de PRO-6 y depende de ARB-7.
  - En Lean: teorema `ModuloProyeccion.editar_conserva_lo_ajeno`, `Proyeccion.lean`.
- **PRO-12.** Editar con el mismo contenido que el ancla vio, con un autor que no es un cálculo, entrega la fuente tal como está hoy.
  - Cómo se comprobaría: **por propiedad**. Sale de PRO-6 y depende de ARB-7.
  - En Lean: teorema `ModuloProyeccion.editar_lo_mismo_no_toca`, `Proyeccion.lean`.
- **PRO-13.** Después de editar y escribir, con un autor que no es un cálculo, los nodos son los mismos, el ancla vigente del nodo guarda el contenido nuevo, queda declarado quién editó, con motivo "edición", sacar el nodo da el contenido nuevo, y el nodo no queda como cambiado afuera por su propia edición. (Texto anterior: "Después de aplicar en Grafo el anclar de nuevo que editar entrega", sin lo de sacar ni lo de cambiado afuera. Cambió: editar aplica.)
  - Cómo se comprobaría: **por propiedad**. Se edita, se saca el nodo, se pregunta si cambió afuera y se mira el grafo. Depende de ANC-21 y ANC-37.
  - En Lean: teorema `ModuloProyeccion.editar_reancla`, `Proyeccion.lean`.
- **PRO-14.** Para toda edición con un autor que no es un cálculo, donde `fusionar` muestra un choque, editar contesta choque; y donde editar contesta escribir, `fusionar` deja lo mío.
  - Cómo se comprobaría: **por comparación**. Se corre `fusionar` con la base del ancla, lo mío y lo de ahora, y se compara con lo que editar contesta.
  - En Lean: teoremas `ModuloProyeccion.choque_de_fusion_es_choque` y `escribir_es_lo_de_fusion`, `Proyeccion.lean`.
- **PRO-15.** Para todo "dónde", la parte que editar encuentra es la que la búsqueda de Anclaje ve: la misma fuente de ahora, la misma dirección, el mismo contenido.
  - Cómo se comprobaría: **por propiedad**. Sobre el mismo afuera, lo que editar muestra en un choque es lo que comprobar de Anclaje compara.
  - En Lean: teoremas `ubicar_hallar` y `ubicar_lee`, `Proyeccion.lean`.

### Lo que el módulo no hace nunca

- **PRO-16.** Proyectar, decir qué conserva y sacar no cambian nada. Editar cambia el grafo y el disco solo si escribe, y entonces cambia los dos juntos. (Texto anterior: "Ninguna operación cambia nada: ni el grafo, ni una fuente", y después "Editar cambia el grafo solo si escribe, y ninguna operación escribe en una fuente". Ya no vale: editar escribe la fuente por el puerto de disco.)
  - Cómo se comprobaría: **por comparación**. Se compara el grafo y las fuentes antes y después de cada operación, también cuando editar contesta escribir y cuando el puerto no pudo escribir.
  - En Lean: por la forma de la operación, para proyectar y sacar: no devuelven un estado ni un disco. Que editar no cambia ni el grafo ni el disco cuando no escribe lo dicen PRO-5, PRO-7 a PRO-10, PRO-18, PRO-21 y PRO-22 (todas usan `NoEscribe`). Que cambian juntos cuando escribe lo dice PRO-6. Eso no dice nada de un motor real.
- **PRO-17.** Cuando editar contesta choque o "nada", no entrega ningún texto que escribir, el disco se ve igual y lo que se ve del grafo queda igual. (Texto anterior: "no entrega ningún texto que escribir ni ninguna operación de Grafo". Cambió: ya no hay operación que entregar; se aplica. Y el disco se ve igual: antes no se decía.)
  - Cómo se comprobaría: **por propiedad**. Se revisa lo que editar entrega en cada choque y se compara el grafo.
  - En Lean: por la forma de la operación, para el texto: esas dos respuestas no tienen dónde llevar un texto de fuente. Para el grafo, ley `ModuloProyeccion.Cumple.choca_si_cambio` y las demás que usan `NoEscribe`. Eso no dice nada de un motor real.

Editar, un cálculo y los reportes:

- **PRO-18.** Para todo autor que es un cálculo, editar no escribe: decide "nada", lo que se ve del grafo queda igual y el reporte dice "no se hizo". Escribir con un cálculo de autor dejaría el nodo como cambiado por su propia edición, porque anclar de nuevo no lo acepta.
  - Cómo se comprobaría: **por propiedad**. Se edita un nodo anclado, con la parte sin cambios, con un autor que es un cálculo, y se compara el grafo.
  - En Lean: ley `ModuloProyeccion.Cumple.calculo_no_edita`, `Proyeccion.lean`.
- **PRO-19.** Editar entrega siempre un reporte bien hecho: todo aviso dice qué pasó, y todo "no se hizo" trae al menos un aviso que dice por qué (el choque, no poder mirar, el nodo sin ancla, el autor que es un cálculo, el puerto que no pudo escribir y la verificación que no pasa). (Texto anterior: la lista no incluía el puerto ni la verificación.)
  - Cómo se comprobaría: **por propiedad**. Se edita en cada caso de PRO-5 a PRO-10, PRO-18, PRO-21 y PRO-22 y se revisa el reporte.
  - En Lean: ley `ModuloProyeccion.Cumple.editar_reporta`, y teorema `ModuloProyeccion.no_se_hizo_trae_aviso`, `Proyeccion.lean`.
- **PRO-20.** Un choque es "no se hizo" por el estado de afuera: lo que se ve del grafo no cambia y el aviso dice que la parte ya no dice lo que se vio, o que ya no está.
  - Cómo se comprobaría: **por propiedad**. Se cambia o se borra la parte y se revisa el reporte de editar.
  - En Lean: leyes `ModuloProyeccion.Cumple.choca_si_cambio` y `ModuloProyeccion.Cumple.choca_si_falta`, `Proyeccion.lean`, para el grafo, el disco y el choque. Que el aviso sea "del estado de afuera" no tiene respaldo: es de la implementación de referencia (`editarRef`).

Escribir en el disco:

- **PRO-21.** Para todo nodo anclado, con un autor que no es un cálculo, cuya parte dice lo que el ancla vio, cuya regla se conoce y para el que la verificación pasa, si el puerto de disco contesta "no pude" al escribir, editar no escribe: decide "nada", el disco se ve igual, lo que se ve del grafo queda igual y el reporte dice "no se hizo". El archivo y el grafo cambian juntos o no cambia ninguno.
  - Cómo se comprobaría: **por propiedad**. Se prepara una fuente en que no se puede escribir, se edita y se compara el disco y el grafo antes y después.
  - En Lean: ley `ModuloProyeccion.Cumple.puerto_no_pudo`, `Proyeccion.lean`.
- **PRO-22.** Para todo nodo anclado, con un autor que no es un cálculo, cuya parte dice lo que el ancla vio y cuya regla se conoce, si en el texto que se iba a escribir la dirección del ancla no nombra una sola parte con el contenido nuevo, editar no escribe: decide "nada", el disco se ve igual, lo que se ve del grafo queda igual y el reporte dice "no se hizo", con su aviso.
  - Cómo se comprobaría: **por propiedad**. Se edita con un contenido que, puesto en la fuente, deja la dirección sin nombrar la parte, y se compara el disco y el grafo. Se comprueba aparte que la verificación pasa si y solo si buscar el "dónde" en el texto nuevo halla el contenido nuevo (`verifica_hallar`).
  - En Lean: ley `ModuloProyeccion.Cumple.no_verifica`, `Proyeccion.lean`. La verificación es `ModuloProyeccion.verifica`, y el teorema `ModuloProyeccion.verifica_hallar` dice qué asegura.
- **PRO-23.** Después de editar y escribir, con un autor que no es un cálculo, el disco dice en la fuente el texto que editar entregó, dice en las demás fuentes lo mismo que antes, y buscar el "dónde" del ancla halla el contenido nuevo. Por eso comprobar el ancla nueva contra ese disco contesta "igual".
  - Cómo se comprobaría: **por propiedad**. Se edita, se lee cada fuente del disco y se comprueba el ancla que quedó. Sale de PRO-6 y PRO-22, y depende de PUE-3 y PUE-4.
  - En Lean: teorema `ModuloProyeccion.editar_en_el_disco`, `Proyeccion.lean`.
- **PRO-24.** Si editar no escribe, el disco dice lo mismo que antes en todas las fuentes.
  - Cómo se comprobaría: **por comparación**. Se lee cada fuente antes y después de editar en cada caso en que no escribe. Sale de PRO-5, PRO-7 a PRO-10, PRO-18, PRO-21 y PRO-22, y depende de PUE-1.
  - En Lean: teorema `ModuloProyeccion.no_escribe_no_toca_el_disco`, `Proyeccion.lean`.

"No inventa reglas de proyección" es PRO-1. "No reconoce partes por su cuenta" es PRO-15.

## Implementaciones que no cumplen

- La que tira el texto; la que lo arregla por su cuenta: PRO-1, PRO-2. Está demostrado que
  tirar el texto no cumple.
- La que devuelve otra cosa que lo que entró: PRO-3, PRO-4.
- La que escribe en algún lado un nodo que no está atado a nada: PRO-5.
- La que no escribe nunca: PRO-6. Está demostrado.
- La que escribe sobre la versión vieja de la fuente y pisa lo ajeno: PRO-6, PRO-11. Está
  demostrado.
- La que deja el nodo sin anclar de nuevo: PRO-6, PRO-13. Está demostrado
  (`escribir_sin_reanclar_no_cumple`). Es el caso del concilio: el archivo decía "b" y el
  ancla seguía en "a".
- La que deja editar a un cálculo: PRO-18. Está demostrado (`calculo_que_edita_no_cumple`).
- La que escribe sin verificar y deja la dirección sin nombrar la parte: PRO-22. Está
  demostrado (`escribir_sin_verificar_no_cumple`). Después de escribir, el próximo comprobar no
  diría "igual".
- La que escribe el archivo y cambia el grafo aunque el puerto no pudo escribir: PRO-21.
- La que dice "no se hizo" sin aviso: PRO-19.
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
- **El anclar de nuevo guarda lo que se escribió, no lo que se volvió a leer.** Editar verifica
  antes de escribir (PRO-22), así que lo que se escribió es lo que la dirección nombra. Si
  después otro cambia la fuente, lo dirá el próximo comprobar.
- **Qué hacer cuando la verificación no pasa.** Editar no escribe y lo dice. No propone otra
  dirección ni otra forma de escribir.
- **Dónde se declaran las reglas de lectura.** Son contenido declarado, y alguien las declara.
  Si es en el grafo, en el store o en un paquete no está dicho. Aquí llegan como dato.
- **Cómo se resuelve un choque.**
- **Una proyección a texto que conserve todo el grafo.** El único ejemplo es la identidad.
- **Editar por una proyección con pérdida.** El spec general lo permite; este módulo solo
  edita por la parte anclada.
- **La decisión "nada" no dice por qué.** Sin ancla, sin poder mirar, sin regla y con un
  cálculo dan la misma decisión. El porqué está en el aviso del reporte, y no lo clasifica
  este módulo.
- Como referencia de un módulo ya separado: `kimun/src/kimun/kernel/projection/write.cljc` y
  `kimun/src/kimun/kernel/projection/merge.cljc`, que fusionan por líneas.
