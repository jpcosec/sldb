# Crítica al borrador 1 del whitepaper (versión agy)

Revisión dura de `docs/spec/principios/README.md` (6 principios, ya sin `kimun`) y `evidencia.md` contra las fichas y los criterios acordados con JP, incluido el filtro de no depender de conocer cosas externas.

## 1. Errores (fichas, origen, estado `Hoy` y contradicciones resueltas en silencio)

1. **`1.2` resuelve en silencio el punto abierto 4 y cita mal su origen.** Afirma «Lo que no se eligió queda en su archivo y no es asunto de sldb» sin marcarlo abierto; eso resuelve `C-149`/`K-087` contra `C-162` (dueño, 2026-10-20) y `P-086` (sección no declarada = error). `evidencia.md` cita `JP (J-070)`, pero `J-070` solo trata seguimiento parcial, no ruido estructural.
2. **`3.3` y el punto abierto 2 siguen tomando partido.** `3.3` afirma «El modelo es consecuencia, no requisito» y el punto 2 dice «Está decidido que una fuente no necesita modelo», pese a que `evidencia.md` lista `en contra K-025, K-085, C-071` («todo documento pertenece a una clase»).
3. **`4.1` esconde su choque con `DA1`.** `evidencia.md` anota `en tensión A-017, C-189` en `4.1`, pero esa contradicción no figura en «Lo que este documento no decide» en `README.md`, mientras `6.1` se apoya en `A-017`.
4. **`2.3` marca `Hoy: se cumple` de forma falsa y omite `(candidato)` y `C-07`.** `A-026` prueba que escrituras sin documento firmado (`track/untrack`, modelos, `delete_document`, DAG semántico) no registran autor, y `K-164` registra pérdida de `--reason`. Además «una máquina propone: no declara» viene de `K-022`/`K-093`/`K-145` (sin confirmación para `sldb`) y oculta la tensión con `K-097` («el humano tiene la autoridad máxima»).
5. **`2` marca `Hoy: se cumple`, contradiciendo a `2.2`.** Si hoy hay relaciones declaradas a mano que se pierden al borrar la caché (`CAP-046`, dicho en `2.2`) e índices versionados que chocan en merge (`C-044`), el estado real de `2` es `en parte`.
6. **`5.2` omite `(candidato)` y conflictos en contexto.** `evidencia.md` reconoce que «lo desconocido es agente (`A-001`, `A-018`)», pero `README.md` no lo marca `(candidato)` como promete en las líneas 66–67. Tampoco señala que el manejo de contradicciones en contexto (`K-023`, `K-068`, `K-095`) no existe hoy.
7. **`1.4` excede las fichas y `evidencia.md` rebaja `J-066`.** `1.4` promete volver a escribir *cualquier* fuente leída (incluyendo interfaces derivadas como `argparse`, que ni `C-001` ni `J-066` prometen). En `evidencia.md`, `J-066` figura como `paráfrasis` aunque tiene cita textual de JP sobre escribir código.
8. **`6.3` trae el `Rechaza` de `6` y `evidencia.md` omite `C-006`/`C-016`.** «Una función que solo funciona con los documentos del propio sldb» rechaza acoplar el producto a su instancia (`C-006`, `C-016`, propios de `6`), no la autoaplicación (`C-007`, `C-011`, `P-039`, `P-040`).
9. **`2.2` nombra implementación («caché») y `1.3` se contradice en `Hoy:`.** «Caché» viola la regla de no nombrar almacenamiento en el cuerpo; `1.3` dice «no guarda una copia» y cuatro líneas abajo promete en `Hoy:` «guardar una fuente entera» (`J-071`) sin abrir el conflicto.

## 2. Lo que falta (principios `what`/`why` que rechazan casos reales hoy sin cobertura)

1. **No duplicar a mano lo que ya se deriva (`C-011`, `K-122`, `P-040`, candidato).** Ninguna proposición rechaza mantener a mano documentación o inventarios que el sistema ya deriva de una fuente.
2. **Trazabilidad de justificación y no autenticación (`P-067` D7 del dueño, `K-019`, `K-071`).** La intro dice «no es un juez de la verdad», pero ninguna proposición numerada rechaza emitir resultados de reglas sin explicación trazable ni agregar autenticación de usuarios a `sldb`.
3. **No persistir resultados calculados como dato (`A-016`, `C-165`, `C-181`, `C-207`, `P-068`).** `2.2` solo exige poder borrar lo recalculable; no rechaza guardar `anchor_state` o resultados de reglas como datos fijos del store.
4. **Separación entre significado y forma superficial (`C-027`, `P-011`, `A-031`, candidato).** Sin esto, `1.1` solo describe un árbol sintáctico y no justifica por qué `sldb` no es un conversor de formato.
5. **Contradicciones dentro de un mismo contexto (`K-023`, `K-068`, `K-095`, candidato).** `5.2` no rechaza que dos afirmaciones incompatibles en un mismo contexto se resuelvan eligiendo una en silencio o bloqueen el resto.

## 3. Lo que sobra (es `cómo`/`dónde` o solo se entiende conociendo el repo)

1. **`6.3` («sldb se usa a sí mismo en las mismas condiciones»).** Pasa el mismo fallo que el principio 7 retirado: para un lector externo que no conoce el repositorio interno de `sldb` no dice qué es el producto, y su `Rechaza` repite `6`. Es una **regla de trabajo del equipo** (como `kimun`) que va a `evidencia.md`; lo que sí es principio autónomo es «no duplicar a mano lo derivable» (punto 2.1).
2. **Segunda frase de `6.1` («Lo que hoy vive suelto… entra a ese mecanismo») y su `Rechaza` («transición de estado»).** Solo se entiende conociendo la deuda actual de `RelationDoc` en `sldb`; es una regla de migración interna (va a `evidencia.md`), no un principio atemporal del whitepaper.
3. **`4.3` (cambiar el formato no cambia el dato).** Es un **cómo** (normalización de huellas según criterio, `C-066`, `C-168`), además sin `(candidato)` y apoyado en `K-060` (que trata vigencia, no formato). Baja al spec colgado de `4` y `4.2`.
4. **`1.3` como proposición separada.** Comparar huellas en vez de archivos es el **cómo** de `1.2` y `4`; la idea `what` («no copia las fuentes como segunda verdad») se funde en `1.2`, las huellas bajan al spec y `J-071` pasa a «Lo que este documento no decide».

## 4. Dónde un lector sin contexto se pierde o depende de conocer otra cosa

1. **El ejemplo único se abandona a mitad del texto.** El precio y el párrafo del impuesto desaparecen en `3`, `4` y `6`, reemplazados por alusiones veladas a piezas del ecosistema actual: «etiquetas» (`semantic_dag`), «alias» (`AnchorDoc` de `pron`), «máquina de estados» (`GO09`), «tipos de tarea» (`deskops`) y «norma de diagramas» (`specIR`).
2. **Términos internos usados sin definición.** «Plantilla» (`1`, `3`, `3.3`), «caché» (`2.2`), «etiqueta» (`2.2`, `3.4`, `5.1`), «alias» (`4`), «máquina de estados» y «transición» (`6.1`) exigen conocer `sldb` antes de leer el documento.
3. **«Fuente», «documento», «parte» y «nodo» cambian de sentido.** En `1.1` un documento es una clase de fuente; en `1.4` y `3.2` «documento» se opone a «código» o a «sección»; en `3` aparece «(nodos)» y no vuelve a usarse.
4. **Auto-contradicción en `1.3`.** Decir «no guarda una copia» y acto seguido en `Hoy:` «guardar una fuente entera también existirá» confunde a cualquiera que no haya leído `J-071`.

## 5. Texto alternativo concreto para cada cambio

- **Glosario de una línea (en «Qué es sldb»):** *«Llamamos fuente a cualquier archivo del proyecto (texto, código o interfaz), parte a una unidad dentro de su estructura, y dato derivado a todo lo que sldb calcula a partir de las fuentes.»*
- **Reemplazar `1.2` y quitar `1.3`:**
  > **1.2.** Seguir es elegir: una fuente puede seguirse entera, en una parte o en un solo dato, sin duplicar el archivo como una segunda versión de la realidad.
  > - Por qué: casi nunca importa un archivo entero; importa la función del precio o el párrafo del impuesto, y una copia termina discrepando.
  > - Rechaza: exigir incorporar o copiar un archivo completo para vigilar una función.
  > - Hoy: en parte. Abierto: puntos 4 (partes no declaradas por un modelo) y 7 (guardar fuentes enteras por partes bajo pedido).
- **Acotar `1.4`:** *«Cuando una fuente admite edición (texto o código), un cambio solicitado sobre lo representado se puede escribir de vuelta en esa fuente.»* (`evidencia.md`: `J-066` como JP textual).
- **Añadir `1.5` (candidato):**
  > **1.5.** Significado y forma superficial se mantienen separados y vinculados, para que las preguntas operen sobre lo que una parte afirma y no sobre cómo está formateada. **(candidato)**
  > - Por qué: si significado y formato se mezclan, reordenar el texto rompe las consultas y sldb se reduce a un conversor.
  > - Rechaza: acoplar las relaciones del párrafo del impuesto al formato concreto en que está escrito. · Hoy: en parte (solo texto).
- **Corregir `2` (`Hoy:`) y reforzar `2.2` (sin «caché» y sin persistir resultados derivados):**
  > En `2`: `Hoy: en parte (aún hay declaraciones en almacenamiento descartable e índices que chocan al mezclar versiones).`
  > En `2.2`: *«Todo lo que se puede recalcular se puede borrar sin perder nada, y ningún resultado calculado (reglas o vigencia de un ancla) se guarda como dato fijo. Lo declarado a mano no puede vivir solo en almacenamiento descartable.»*
  > - Rechaza: guardar como dato fijo si el párrafo del impuesto sigue vigente, o guardar una relación declarada a mano en almacenamiento descartable.
- **Corregir `2.3` y añadir `2.4`:**
  > **2.3.** Cada dato registrado declara su origen (quién lo escribió, con qué autoridad y por qué vía); registrar una afirmación no la vuelve cierta, y una máquina propone pero no declara. **(candidato en alcance de máquinas)** · `Hoy: en parte` (`A-026`, `K-164`). `Abierto: punto 8.`
  > **2.4.** sldb juzga consistencia entre hechos declarados y permite recorrer la justificación de cada respuesta; no verifica verdad externa ni autentica identidades.
  > - Por qué: sin traza nadie puede auditar por qué falló una regla sobre el párrafo del precio, y probar quién es alguien pertenece al entorno externo.
  > - Rechaza: construir autenticación de usuarios en sldb o emitir veredictos de reglas sin explicación trazable. · Hoy: se cumple.
- **Rebajar `3.3`:** *«Leer una fuente por su estructura y comprobarla contra un modelo son pasos distintos: el modelo describe una familia de estructuras, no es requisito para observar la fuente.»* (`Abierto: punto 2`).
- **En `4` (`Rechaza:`):** *«Tratar como ancla un enlace que solo apunta a la función del precio sin recordar qué decía cuando se la citó.»* (elimina «alias» sin contexto).
- **En `4.1`:** añadir `Abierto: punto 9.` · **Quitar `4.3`** (baja al spec de huellas).
- **En `5.2`:** marcar `**(candidato en lo desconocido y conflictos)**` y añadir: *«Dos afirmaciones que se contradicen en un mismo contexto se señalan como conflicto sin elegirse una en silencio ni bloquear el resto.»* (`Hoy: en parte`).
- **Reescribir `6`, `6.1` y reemplazar `6.3` (moviendo autoaplicación y migración de «lo suelto» a `evidencia.md`):**
  > En `6` (`Rechaza:`): *«Incrustar en sldb reglas de negocio de un proyecto o rutas propias del repositorio donde vive sldb.»* (añadir `C-006`, `C-016` a `evidencia.md`).
  > **6.1.** Todo comportamiento que sldb reconoce (reglas, vistas, estados válidos) se declara como dato dentro del mismo sistema, nunca como lógica paralela escondida en código.
  > - Por qué: lo declarado se puede consultar, verificar y relacionar igual que el resto del proyecto; lo escondido en código solo se ejecuta.
  > - Rechaza: programar en código una regla de validación sobre el párrafo del precio en vez de declararla como dato. · Hoy: en parte.
  > **6.3.** Lo que se puede derivar de una fuente no se duplica escribiéndolo a mano. **(candidato)**
  > - Por qué: mantener a mano un resumen de algo derivable crea dos versiones que terminan contradiciéndose.
  > - Rechaza: escribir a mano una lista de las funciones del proyecto cuando sldb ya la deriva del código. · Hoy: en parte.
- **Añadir 3 puntos faltantes a «Lo que este documento no decide»:**
  - **7. Guardar fuentes enteras** (toca `1.2`): cuándo puede guardarse una fuente completa por partes (`J-071`) sin violar «no guardar copias» (`K-031`).
  - **8. Autoridad humana y contradicción** (toca `2.3` y `5.2`): si una persona tiene la última palabra (`K-097`) o si registrar no basta para establecer (`K-145`, `K-022`), y el eje `D-G` (`K-162`).
  - **9. Dónde corre una ejecución anclada** (toca `4.1` y `6.1`): si `sldb` dispara la ejecución (`J-067`) o solo ancla el resultado escrito desde afuera (`A-017`, `C-189`).
