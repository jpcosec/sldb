# Módulo Proyección

Estado: borrador, sin aprobar. Fecha: 2026-11-30. Es el spec del módulo, no del código de hoy.
Su contrato en Lean está en `docs/spec/lean/SldbSpec/Modulos/Proyeccion.lean`. Usa lo general
de `docs/spec/lean/SldbSpec/P2_Proyeccion.lean` y `docs/spec/lean/SldbSpec/Nivel2_Edicion.lean`,
y no lo repite.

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

## De quién depende

- Árboles: leer la fuente de ahora, el contenido de la parte, y reemplazar una parte.
- Anclaje: buscar la parte de un ancla.
- Grafo: el ancla vigente de un nodo, y la operación anclar de nuevo.
- Puertos: abrir la fuente y escribirla. `docs/spec/mecanismos/modulos.md` no lo lista, pero
  dice que Proyección habla con el disco.

## Qué entrega

| Operación | Entrada | Salida |
|---|---|---|
| proyectar | una proyección, el grafo | lo que la proyección saca |
| decir qué conserva | una proyección, el grafo | la parte del grafo que promete no perder, y cuánto pierde |
| sacar | el grafo, un nodo | el contenido que se vio de su parte. Nada si no tiene ancla |
| editar | el afuera, el grafo, autor, nodo, contenido nuevo | escribir, choque, o no se pudo |

Una proyección dice con qué reglas saca, con qué reglas se vuelve a leer lo que sacó, qué
conserva y cuánto pierde. Es comprobable si lo que dice conservar se recupera leyendo solo el
texto que salió.

Editar contesta una de tres cosas:

- **Escribir**: la fuente, su texto entero nuevo, y un anclar de nuevo con el autor de la
  edición y motivo "edición".
- **Choque**: lo que se quería escribir y lo que hay ahora en la parte, o que la parte ya no
  está. No se escribe nada.
- **No se pudo**: el nodo no tiene ancla, o no se pudo mirar afuera.

Cómo decide: lee la fuente de ahora y busca la parte por la dirección del ancla vigente. Si el
contenido exacto de la parte es el que el ancla vio, escribe la fuente de ahora con solo esa
parte cambiada. Si es otro, choque. Se compara el contenido exacto y no lo que la regla
observa: si otro solo reformateó la parte, también es choque, porque escribir encima borraría
su cambio en silencio.

## Qué garantiza

Demostrado en el Lean a partir del contrato:

- Lo que el módulo saca con una proyección comprobable alcanza para recuperar lo que esa
  proyección dijo que conservaba.
- Un documento anclado como una sola parte vuelve tal como estaba, texto igual a texto.
- Al editar, lo que se escribe es la fuente de ahora con solo esa parte cambiada. Lo de antes
  y lo de después quedan como están hoy, no como estaban al anclar. Así se conserva lo que
  otro tocó en otra parte.
- Editar sin cambiar nada escribe la fuente tal como está.
- Después de aplicar el anclar de nuevo, el nodo es el mismo, su ancla guarda el contenido
  nuevo y queda dicho quién editó.
- Donde `fusionar` muestra un choque, editar también. Donde editar escribe, `fusionar` deja lo
  mío. La base de esa fusión es lo que el ancla vio.

## El contrato

Una implementación cumple si:

1. Proyectar entrega lo que la proyección dice, sin poner ni quitar nada.
2. Sacar un nodo da el contenido que guardó su ancla vigente.
3. Sin ancla, editar contesta "no se pudo".
4. Si la parte dice hoy lo que el ancla vio, editar entrega la fuente de ahora con solo esa
   parte cambiada, y el anclar de nuevo.
5. Si la parte dice otra cosa, editar contesta choque, con lo mío y lo de ahora.
6. Si la parte ya no está, editar contesta choque.
7. Si no se pudo mirar, editar contesta "no se pudo".
8. Si no se conoce la regla del ancla, editar contesta "no se pudo": no hay con qué hacer la
   huella del anclar de nuevo.

Qué implementación tramposa descarta cada ley:

| Ley | Descarta |
|---|---|
| 1 | la que tira el texto; la que lo arregla por su cuenta |
| 2 | la que devuelve otra cosa que lo que entró |
| 3 | la que escribe en algún lado un nodo que no está atado a nada |
| 4 | la que no escribe; la que escribe sobre la versión vieja de la fuente y pisa lo ajeno; la que deja el nodo sin anclar de nuevo |
| 5 | la que pisa lo que otro escribió en la misma parte |
| 6 | la que crea la parte de nuevo en silencio |
| 7 | la que escribe a ciegas |
| 8 | la que ancla de nuevo con una huella inventada |

Cuatro de estos casos están demostrados como teoremas: tirar el texto al proyectar, pisar, no
escribir nunca, y escribir la versión vieja.

Así se prueba una implementación: se ancla una parte, se cambia la fuente por otro lado (en
otra parte, en la misma, solo formato, borrando la parte) y se compara lo que editar contesta
y los bytes que entrega.

## Abierto

- **Decisión pendiente (JP): cómo queda adentro la estructura de un documento anclado
  entero.** Las dos salidas están en `docs/spec/modulos/arboles.md`. Sin eso no se puede
  probar "se lo recupera entero o por secciones" para un documento con partes. El contrato
  general ("devuelve el documento tal como estaba") no depende de cuál se tome. Aquí solo
  está probado el caso de una sola parte.
- **Decisión pendiente 11 de `docs/spec/lean/README.md`:** qué tan exacta es la proyección
  original. Este contrato está escrito byte a byte.
- **Editar es más duro que `fusionar` en dos casos.** Si lo de afuera cambió y mi edición no
  cambia nada, `fusionar` deja lo del otro y editar choca. Si los dos dejamos lo mismo,
  `fusionar` no choca (decisión pendiente 9) y editar sí. Los dos salen de la regla "si no es
  lo que se vio, choque".
- **Partes que otro insertó, borró o cambió de orden.** `fusionar` supone las mismas claves en
  las tres versiones. Aquí la clave es una sola, la dirección del ancla. Si otro insertó algo
  antes y la dirección es por posición, editar ve otra cosa en ese lugar y choca.
- **El anclar de nuevo guarda lo que se escribió, no lo que se volvió a leer.** Si al leer de
  nuevo la dirección nombra otra cosa, lo dirá el próximo comprobar.
- **Que el archivo y el grafo cambien juntos.** Editar entrega las dos cosas. No promete que
  las dos se apliquen.
- **Cómo se resuelve un choque.**
- **Una proyección a texto que conserve todo el grafo.** El único ejemplo es la identidad.
- **Editar por una proyección con pérdida.** El contrato general lo permite; este módulo solo
  edita por la parte anclada.
- **La unidad de pérdida** (decisión pendiente 23).
- Como referencia de un módulo ya separado: `kimun/src/kimun/kernel/projection/write.cljc` y
  `kimun/src/kimun/kernel/projection/merge.cljc`, que fusionan por líneas.
