# Ronda 3: crítica del borrador 1 (Claude)
Sobre `../README.md` y `../evidencia.md`, 2026-11-27. Los números son los de las proposiciones del README.

## 1. Errores

**E1. La nota de kimun en `evidencia.md` invierte quién envuelve a quién.** Dice «kimun lo va a
envolver». Las fichas que cita dicen lo contrario. C-134: «Todo lo que viene después va a envolver a
kimun». J-047: «todo lo que viene después [va] a envolverlo». K-141: «kimun reemplazará el núcleo de
sldb». El error viene de `futuro.md` («kimun envolverá a sldb»). Sacarla del README (JP, 2026-11-27) no
corrige la nota.
> Texto para la nota: «…porque el núcleo de kimun va a ser el centro que lo demás envuelva (C-134,
> J-047, K-141); `futuro.md` dice lo inverso y hay que corregirlo.»

**E2. El «por qué» de 1.3 es inventado, y su «Hoy» describe el futuro.** «Una copia es una segunda
versión de la realidad» no está en ninguna ficha. Las razones registradas: no todo se sigue completo,
por eso hashes (J-070); el store guarda punteros, no un «zapato chino» (K-079, K-081). Hoy el store sí
guarda los valores de los campos; guardar fuentes enteras es futuro (J-071).
> Por qué: «detectar un cambio solo exige comparar huellas; guardar el contenido hace crecer lo
> guardado con el proyecto y no agrega nada a la detección.» Hoy: «en parte: se guardan los valores
> de los campos seguidos».

**E3. 2.3 dice más que las fichas («una máquina propone: no declara»).** Los agentes escriben documentos
y queda su autoría (C-172: sin firma, `by: agent` y autoridad mínima). Ninguna ficha les prohíbe
declarar; K-097 está en revisión y choca con K-145.
> Texto: «Registrar no vuelve cierto. Lo que escribe una máquina queda con su origen y menos
> autoridad, y un parecido o la salida de un modelo no se vuelve relación hasta que alguien la firma.»

**E4. El «Hoy» de 2 («se cumple») contradice al de 2.2.** Las relaciones entre etiquetas que solo
viven en la caché (CAP-046) violan también la segunda frase de 2. Hoy de 2: «en parte (ver 2.2)».

**E5. 4.3 no está marcada (candidato)**, y su evidencia es solo contrato (C-066, C-067, C-168).

**E6. 5.2 mezcla una parte confirmada con una de agente sin marcarla.** Lo de «lo que no se sabe se
dice que no se sabe» y «elegir en silencio» viene de átomos (A-001, A-018), sin JP; `evidencia.md` lo
admite. «Hoy: se cumple en lo principal» no dice qué falta.
> Texto: agregar al final «(La parte de lo desconocido y de la ambigüedad: candidato.)». Hoy: «se
> cumple, salvo la reconexión de anclas (punto 5 abierto)».

**E7. El «Hoy» de 5 culpa a la falta de automatización, y su «por qué» es circular.** «No ocurre
solo» no viola 5: sin daemon todo tiene que funcionar (P-074, J-038). Lo que sí lo viola es que una vía
de escritura no revisa lo afectado (`docs update` sin reglas).
> Por qué: «quien depende de una afirmación necesita saber cuándo perdió soporte, y solo revisa si se
> le muestra lo afectado y nada más.» Hoy: «en parte: no todas las vías de cambio revisan lo que
> dependía de lo cambiado».

**E8. Dos «Hoy» mal puestos.** En 3.3, «no se cumple» exagera: leer Markdown como árbol no exige
plantilla (CAP-001) y anclar un símbolo de código no exige modelo (CAP-058). En 4.2, «en parte» es
vago: hoy nada se nombra por su huella (los nombres son `Modelo:nombre`).
> Hoy de 3.3: «en parte: se lee y se ancla código sin modelo; seguir un documento todavía exige uno».
> Hoy de 4.2: «se cumple en lo que rechaza; qué es la identidad sigue abierto».

**E9. 6.1 se contradice con 1.1.** Su «por qué» dice «lo escrito en código solo se puede ejecutar».
Pero 1.1 dice que el código es una fuente con estructura que sldb lee, consulta y relaciona.
> Por qué: «lo declarado como dato lo pueden leer, verificar y relacionar todos con el mismo
> mecanismo; un comportamiento escondido dentro del programa solo se conoce ejecutándolo.»

## 2. Lo que falta

**F1. Una sola puerta: ninguna operación existe solo en una vía de acceso.** La sostienen J-016 (JP
textual: «toda cara tenga su operación»), C-051, A-008 y C-041. 6.2 solo exige que las vías verifiquen
igual. Nada rechaza hoy que un consumidor lea los archivos internos del índice porque falta la
operación (C-041) o use funciones de la línea de comandos como biblioteca (C-017).
> Texto (6.3 nueva): «Todo lo que se puede hacer con sldb existe como una operación suya, y cada vía de
> acceso solo la expone. Por qué: si algo existe solo en una vía, quien usa otra tiene que imitarla o
> meterse en los archivos internos, que cambian sin aviso. Rechaza: que otro sistema lea los archivos
> internos del índice porque falta la operación de lectura. Hoy: no se cumple.»

**F2. 6.2 perdió «antes de escribir».** Sin eso, 6.2 no rechaza el caso real de C-101: una relación con
tipo o cardinalidad inválidos que hoy se escribe y se detecta después.
> Texto: «Toda vía de acceso ejecuta la misma operación completa: se propone el cambio, se verifica, y
> solo si pasa se escribe.» Rechaza, agregar: «guardar una relación inválida y avisar después».

## 3. Lo que sobra

**S1. 4.3 es un cómo.** Dice cómo se calcula el cambio (sobre la forma que se observa, sin
formato). El criterio del README la manda al spec, y además es solo un contrato. Su caso (la
sangría) cabe como segunda frase del «por qué» de 4.2.

**S2. 6.3 actual es una regla de trabajo, no de sldb.** «La prueba barata de que lo genérico lo es» es
un criterio de verificación del equipo: si cambia, sldb sigue siendo sldb (falla la prueba 1). Su caso
es hipotético. Que el producto no nombre su propio repositorio (C-006) es lo único que rechaza algo
real, y cabe en 6. Reemplazarla por F1.

## 4. Dónde se pierde un lector sin contexto

**L1. Proyecto o store.** El cuerpo dice «proyecto» donde las fichas dicen store (C-069, J-005), y un
repositorio puede enlazar varios stores: 3.2 y 3.4 hacen entender una sola instancia.
> Texto, tras «Qué es sldb»: «Lo que sldb registra de un conjunto de fuentes se llama **store**; un
> proyecto puede tener uno o varios, enlazados.» Usar «store» en 3.2 y 3.4.

**L2. Términos sin definir.** Huella, ancla, modelo, plantilla, caché, índice y etiqueta aparecen sin
definir; «modelo» se usa en 1 («plantilla») antes de explicarse en 3.3.
> Texto: un bloque de cinco líneas antes de las proposiciones. «**Huella**: un resumen de una parte
> que cambia si la parte cambia. **Ancla**: el vínculo de una afirmación con su soporte. **Modelo**:
> la estructura común de una familia de fuentes. **Relación**: un vínculo con tipo entre dos partes.
> **Store**: ver L1.»

**L3. El ejemplo no se repite.** Los «Rechaza» usan etiquetas, ítems de lista y transiciones, y el
precio con impuesto aparece solo una vez.
> Rechaza, por proposición: en 1.2, «vigilar la función del precio sin seguir el resto del
> archivo»; en 3.2, «el párrafo apunta a la frase del impuesto, no al documento»; en 4.1, «el párrafo
> se apoya en "la prueba del precio pasa"»; en 5.1, «borrar la función deja el párrafo marcado sin
> soporte»; en 2, «editar la ficha generada de la función no cambia la función».

**L4. «El problema» descarta la base de datos, y 1.3 anuncia que sldb guardará fuentes enteras:** el
lector concluye que sldb se vuelve lo que rechaza. Agregar en 1.3: «y no cambia dónde está la realidad (1)».

**L5. Mismo criterio que sacó la 7: proposiciones que solo se entienden conociendo otra cosa.**
- 6.1: «una transición que no pertenece a ninguna máquina de estados» supone conocer el flujo de
  tareas del desk. Rechaza: «un cambio de estado de un documento (por ejemplo, de borrador a
  aprobado) que no está declarado en ningún lado y solo existe en el programa».
- 2.2 y 3.4: «relaciones entre etiquetas» supone conocer las etiquetas semánticas de sldb. Usar el
  ejemplo: «la declaración "este párrafo trata de impuestos" no puede vivir solo en algo que se borra».
- 1.1: «rechaza definir sldb como un sistema de documentos Markdown» solo tiene sentido conociendo la
  definición vieja, y ya lo dice «Lo que sldb no es». Sacar esa frase de 1.1.
- 6.3 (sldb usado sobre sí mismo) supone conocer la autoaplicación del repo: otra razón para S2.

**L6. «Hoy» sin valores fijos** («en lo principal», «es la dirección»; en 1.4, «documentos» quiere
decir solo Markdown con modelo). Usar cuatro valores (se cumple, en parte, no se cumple, no aplica) y
decir siempre la excepción.
