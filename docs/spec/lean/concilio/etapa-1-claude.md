# Revisión de la traducción a Lean, etapa 1 (Claude)

Compila (`lake build`, 28 trabajos, sin `sorry`). Lo que sigue lo comprobé además con archivos de
prueba aparte, que borré. Los nombres de principios son los de `fundamentos.md` vigente.

## 1. Mal traducido

1. **`Eje.cruce`, el alcance.** El comentario dice "mira tanto como el que menos miró". El código
   da `parte` cuando `a` miró una parte y `b` no pudo mirar. Comprobado: `cruce a b` con
   `a = parte "x"` y `b = nada "sin índice"` devuelve `parte "x"`. Debería ser `nada`. Spec:
   "una respuesta no puede esconder lo que no sabe" (README, "Lo que resulta"). `cruce_alcance`
   solo prueba la dirección fácil (si dice `todo`, los dos dijeron `todo`).
2. **`Grafo.anclar`: lo que dice el hecho observado.** Guarda `dice := .texto donde`. Spec: el
   nodo recuerda "el contenido de la parte y una huella" (README, "Afuera, y los sensores"). El
   hecho observado debería decir el contenido, no el lugar. `Ancla` tampoco guarda contenido.
   Sin contenido no se puede decir "sobre lo observado manda el archivo".
3. **`Grafo.relacionar` no tiene autor.** README: "que dos cosas sean la misma es una relación
   que alguien declara" (P1) y criterios P6: "rechaza una relación registrada sin autor".
   `relacionar` y `crearNodo` no dejan ningún hecho. `mismaQue` y `solo_relacionar_relaciona`
   dicen "solo se declara" y la declaración no tiene quién. Hoy se escapa al principio 6.
4. **`Grafo.retirar` no baja la consecuencia.** README: "si borran la función, queda declarado
   que ya no está [...] y la consecuencia baja como cualquier otro cambio". `enDuda` solo mira
   `cambioAfuera`; retirar un nodo no pone en duda a quien se apoyaba en él. Y ningún `Dicho`
   expresa "el archivo desapareció" (`cambioAfuera` exige una huella nueva).
5. **`reanclar_deja_firme` limpia a los dependientes.** README: la duda del párrafo la ve "quien
   revisa, y lo resuelve anclando de nuevo". En el modelo, volver a anclar la *función* deja
   firme a todo lo que alcanza a ella, sin que nadie haya revisado el *párrafo*. El anclaje
   dice "vi la función nueva", no "el párrafo sigue siendo cierto". Ver sección 5.
6. **`notarCambio` no compara nada.** Spec: el sensor nota que "la huella cambia si el contenido
   cambia". Aquí cualquiera dice `cambioAfuera h`, incluso con la misma huella del ancla, y no
   hay relación entre contenido, regla y huella. El caso abierto de criterios ("reformatear")
   no se puede ni escribir.
7. **`P6.autoriaBien` no es una invariante del modelo, es una hipótesis.** Un cálculo no declara,
   pero `Grafo.decir` acepta cualquier hecho. Comprobado: `decir` con autor `calculo` y
   `como := declarado` da un grafo con `¬ autoriaBien`. Solo `decir_autoria`, `retirar_autoria`
   y `aceptar_autoria` tienen la hipótesis; `anclar`, `notarCambio`, `reanclar` y `actuar` no
   tienen teorema, y con autor `calculo` la rompen. Un sensor del sistema que observa es
   justo ese caso (estructuras, "función de detección").
8. **`P5.lo_que_sobra_entro` contradice a `Nivel2.pedir`.** Un archivo dice "los hallazgos son
   una lista, no una puerta"; el otro dice que solo se escribe si `comprueba` pasa. Spec
   (criterios P5): lo que sobra entra igual "y es error solo si el modelo dice que no admite
   nada más". Con modelo cerrado, ¿es hallazgo o puerta? Hoy el modelo contesta las dos cosas.
9. **`P5.ejes_independientes` no dice lo que anuncia.** README del lean: "los ejes no se
   mezclan". Spec: una relación "es de estructura o de significado, y las dos clases no se
   mezclan". El teorema solo dice que agregar una relación de un tipo no toca las de otro tipo.
   No hay clase de relación, ni que una relación sea de una sola clase.
10. **`Proyeccion.reglas`.** Spec P2: la correspondencia "la fija un juego con sus reglas". Aquí
    `reglas : String` no entra en ninguna condición. La arbitrariedad del paso signo-símbolo
    (un grafo, muchos textos) no está: `salir` y `entrar` son funciones.

## 2. Vacío o tramposo

1. **`Comprobable` se cumple ignorando el texto.** `entrar := fun _ g => g` con cualquier `salir`
   y `conserva` cumple `ida_y_vuelta` y `solo_lo_conservado` (comprobado). "Se puede comprobar
   volviendo" no prueba nada si volver no lee lo que salió. Solo `Exacta` exige algo
   (`vuelta_e_ida`). `Pierde` también es trivial: `conserva := fun _ => vacio`. Spec: "si pierde
   algo, midiendo cuánto": no hay medida.
2. **`pedir_igual_por_toda_entrada` es `rfl`.** `pedir` ignora `_e` por definición. No se
   puede fallar. Además `comprueba` y `cambio` son parámetros libres de Lean: la regla no es
   un nodo (P4), y `cambio : Grafo → Grafo` puede borrar lo que quiera.
3. **Los teoremas "ninguna operación quita X" listan a mano las operaciones.** `nodos_permanecen`,
   `siguiente_no_retrocede`, `firmes_permanecen`, `solo_relacionar_relaciona`. Faltan `actuar`,
   `pedir`, y en parte `aceptar` y `descartar`. Con `pedir` y `cambio := fun _ => vacio` no
   vale ninguno. No hay un tipo `Op` cerrado con un `paso`: la garantía "todo lo que se hace es
   una operación suya" (criterios, nivel 2) no se puede enunciar.
4. **`nodos_permanecen` y "nunca reutilizada" valen porque no existe borrar.** README: "quitar de
   verdad los nodos que quedaron sin apoyo es una limpieza aparte, posterior y pedida". Sin esa
   operación, la identidad no se puede reutilizar por construcción (`siguiente` solo sube) y
   el teorema no prueba nada. Con la limpieza, `siguiente_no_retrocede` pasa a ser lo que importa.
5. **`stores_distintos`** (`a.store ≠ b.store → a ≠ b`) es igualdad de estructuras. No hay
   nombres ni relación entre stores en el modelo. "Un nombre vale dentro de su store" no está
   dicho. Una relación entre dos stores no se puede escribir (`Relacion` usa `Ident` local).
6. **`noHay_no_es_noSeMiro`** es disyunción de constructores. `Consulta α := Grafo → Respuesta α`
   deja devolver `{[], todo}` sobre cualquier grafo: falta la solidez (si dice `todo`, no hay
   nada que encontrar). Es el caso de criterios P8 ("nada cambió" sin huellas con qué comparar).
   "Preguntar no cambia la red" es por tipo: en Lean una función no puede cambiar nada.
7. **`actuar_tiene_autor`** vale para cualquier nodo con un hecho declarado, no para reglas. El
   efecto, el sujeto y el dicho los pone quien llama: `actuar` no lee nada de la regla.
   `actuar_no_declara` es por la definición de `Efecto`, que el spec de fundamentos no limita.
   Además `declaroA` toma el *primer* hecho declarado sobre el nodo sea cual sea su `dice`: quien
   declara "retirado" antes pasa por autor. Y una regla retirada sigue actuando.
8. **`cambio_baja` y `cambio_es_local`** repiten la definición de `enDuda` (alcanzar a un nodo
   movido). Lo que el spec afirma como sustancia, "no se lo lleva todo, se sostienen por otro
   lado", no está: `enDuda` es existencial sobre caminos, y un nodo con un apoyo movido y otro
   firme queda en duda. Está en "Abierto", pero los nombres de los teoremas prometen más.
9. **`recalcular_idempotente`, `limpiar_y_recalcular`, `enDuda_sin_calculados`** salen de que
   `derivar` es pura y de que `movido` solo mira lo observado. `Calculo` ve solo hechos, no
   relaciones ni anclas, así que no puede representar "un índice o una respuesta" del README ni
   la certeza como hecho calculado.
10. **`fusionar` esquiva el problema.** `Partes K C := K → C` supone claves comunes a las tres
    versiones. Alinear "la misma parte" entre la versión vista y la actual es el punto abierto
    "reconocer una parte" y la edición estructural. Aquí no entran inserciones, borrados ni
    reordenes. Además `base` no tiene relación con lo que el ancla vio (no hay contenido).
11. **`resolver_no_elige`** es la definición de `resolver`. `[a, a]` da `varios`: no hay noción
    de candidatos distintos.
12. **`vacio_bien`, `*_bien`** prueban solo 3 de 11 operaciones, y `Bien` no pide que los hechos
    hablen de nodos o relaciones que existen, ni `Nodup`. `reanclar` sobre un nodo inexistente
    ata un ancla a nada, y `Bien` ya no vale; no hay `reanclar_bien`.

## 3. Falta

- `fundamentos.md`, P7: "dos apoyos solo cuentan como dos si son independientes" y
  "algunos nodos quedan sin ningún apoyo" (README). `tieneApoyoFirme` está definido sin teorema.
- `fundamentos.md`, P4: la acción "se sostiene o cae como los demás (principio 7)".
- `estructuras.md`, "Hecho": "en qué se apoya" y "papel" no son campos de `Hecho`. La columna
  "Vale mientras" de la tabla no tiene predicado; en P7 la duda es de nodo, no de hecho.
- `estructuras.md`, "Ancla": "con qué regla se leyó [...] dos lecturas dan dos huellas" y
  "anclar de nuevo es un hecho declarado, con autor *y motivo*" (`reanclar` no trae motivo).
- `estructuras.md`, "Nodo": lo que un nodo lleva (anclaje, detección, proposición, estructura,
  algo ejecutable); README, "Adentro": "esas cosas también pueden tener relaciones".
- `README.md`, "Entrar y volver a salir": "se lo recupera entero o por secciones" y "se cambia
  el nodo y se proyecta de nuevo a su archivo, sin tocar el resto". `ProyeccionOriginal` no
  tiene instancia ni teorema.
- `README.md`, "Entrar y volver a salir": juntar y sintetizar, y "cuando el plazo cambia se
  sabe en qué tres lugares está escrito" (consulta de los anclajes de un nodo de significado).
- `README.md`, "Familias": variación ("iguales salvo una parte de más"), "un documento sin modelo
  es un árbol de partes", "cada cosa se dice una vez, en su eje".
- `README.md`, "Lo que resulta": "lo que alguien declaró no puede quedar guardado junto con lo
  que se borra" (es de almacenamiento; el modelo usa una sola lista con filtros).
- `README.md`, "Editar": "sobre lo observado manda el archivo; sobre las consecuencias, la red".
- `criterios.md`: "las reglas son nodos y valen por cualquier puerta" (P4), "un cambio se aplica
  sobre la versión que se vio" (nada une `base` con el ancla).

## 4. Sobra

- `Entrada` (cli, mcp, http, web): el spec habla de "entradas" sin nombrarlas, y el núcleo no
  pone nombres.
- `Efecto` con tres casos y `actuar`/`declaroA`: vienen de `abiertos/hooks.md`, sin aprobar.
- Los constructores privilegiados `Dicho.retirado` y `Dicho.cambioAfuera`: el núcleo "no
  interpreta el texto libre" pero sí conoce estos dos. Ver sección 5.
- `Autor` con `nombre : String`, `Modelo`, `Calculo`, `Proyeccion`, `Direccion`: objetos de Lean,
  no nodos. Contradicen en el modelo el principio 4 (lo que el sistema hace vive en la red).
- `Alcance.parte`: el spec distingue "no hay" de "no se miró"; `parte` es una tercera cosa.
- `Proyeccion.reglas` y `Ancla.regla`: campos que ningún teorema usa.
- `Grafo.descartar` sin autor, y `aceptar` sin comprobar que `h` esté o sea `propuesto`.
- `siguiente`: contador secuencial compartido entre nodos y relaciones. El spec no lo pide.

## 5. Decisiones del modelo que le tocan a JP

1. **¿Quién revisa, y qué se re-ancla?** Si re-anclar el apoyo (la función) limpia la duda de los
   dependientes, o si cada dependiente necesita su propia revisión con autor. Hoy el modelo elige
   lo primero en silencio.
2. **¿La duda es del nodo o del hecho?** Estructuras la pone en el hecho ("en qué se apoya"),
   el modelo en el nodo (`enDuda`).
3. **El tiempo.** `cuando : Nat` lo pone quien llama; nada obliga a que crezca. `movido` compara
   esos números.
4. **¿Un cálculo observa?** `autoriaBien` dice que no. Un sensor del sistema que nota un
   cambio es un cálculo. O el sensor firma la persona que lo declaró (como en P4), o `observado`
   admite autor `calculo`.
5. **¿Retirar es definitivo?** `retirado` es permanente: no hay "reponer". El spec no lo dice.
6. **¿El núcleo conoce "retirado" y "cambio"?** Si son constructores, el núcleo tiene tipos de
   hecho. Si son texto, el núcleo no puede ver que algo se retiró ni que algo cambió.
7. **Dos ediciones iguales no chocan** (`fusionar`: `mio = suyo ≠ base` queda). El spec dice "si
   tocó la misma [parte], hay un choque". Es lo que hace git, pero no es lo escrito.
8. **Modelo cerrado: ¿hallazgo o puerta?** (sección 1, punto 8).
9. **`mismaQue` no es simétrica ni transitiva.** Decir "es la misma que" una vez, ¿vale en los
   dos sentidos? ¿Se declara cada dirección?
10. **¿`aceptar` conserva la propuesta?** Hoy sí; el spec dice que lo propuesto "se puede
    quitar", no cuándo.
11. **Una regla fuera de la red.** El modelo deja `comprueba`, `Calculo` y la regla de `actuar`
    como parámetros de Lean. Es lo que impide traducir el principio 4. O se acepta como límite
    del modelo de referencia, o las reglas pasan a ser nodos con contenido interpretable.

## 6. Los puntos "Abierto"

- **Grados de certeza / otro apoyo (P7).** Bien planteado, pero primero hay que decidir 5.1: sin
  saber qué anula la duda, "sostenerse por otro lado" no se puede definir. Respuesta que
  propongo: una duda se anula por una revisión declarada sobre ese nodo (con autor), o si
  *todos* sus apoyos están firmes; con un apoyo firme y otro movido el nodo queda `suelto`, no
  en duda. Los ciclos: la duda es punto fijo, y un ciclo sin nada movido no la crea.
- **Ciclos de apoyos.** `Alcanza` los admite y es correcto para "en duda" (alcanzabilidad).
  Solo molestan cuando se pida "todos firmes"; ahí un ciclo se resuelve por punto fijo mínimo.
- **Reformatear (P7, criterios).** Mal planteado como pregunta sobre la huella: el modelo
  necesita primero que la huella sea función de `regla` y contenido. La respuesta natural: la
  regla del ancla decide qué cuenta como cambio (normalizar espacios es parte de la regla); si
  la huella no cambia, no hay hecho. Si cambia, hay duda y la revisión la baja.
- **Exactitud de la proyección original (P2).** Bien planteado. Propongo que sea por `D`
  normalizado y que la proyección diga su regla; byte a byte solo para formatos sin forma
  libre. Es lo que ya dice P2: toda proyección dice con qué reglas.
- **Valor actual con varias observaciones (Nivel2).** Bien. Respuesta: la última observación
  del ancla más reciente (lo que el modelo ya asume), y que el spec lo diga.
- **Quién firma lo que calcula una regla (P4/P6).** Mal planteado como dilema: no son
  excluyentes. El autor es quien declaró la regla (P4); el hecho, además, es `calculado`
  (P6). `Autor.calculo` sobra salvo para sensores propios del sistema (5.4).
- **Hooks.** Falta traducir hooks después de aprobar `abiertos/hooks.md`. Mientras tanto
  `actuar` y `Efecto` deberían salir.
- **Anclar una parte que contiene otras.** Propongo un nodo por ancla y la contención como
  relación: así "un anclaje crea solo un nodo" se mantiene.
- **Reconocer una parte al volver a entrar.** Bien, y es el punto más duro: de él depende
  `fusionar`. Sin respuesta, `fusionar` solo sirve para claves ya conocidas.
- **Juntar y sintetizar.** Bien: lo declara una persona o un agente. Falta la relación y el
  hecho; hoy ni `mismaQue` tiene autor (sección 1, punto 3).
- **Modelo semántico y variación/herencia.** Bien planteados. Se pueden traducir recién cuando
  existan los tipos de relación que usan.
