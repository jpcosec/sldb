# Revisión de concilio — etapa 1 (agy)

Revisión de `docs/spec/lean/SldbSpec/` frente a `fundamentos.md`, `README.md`, `estructuras.md` y `criterios.md`.

## 1. Mal traducido

- **`P2_Proyeccion.lean` (`Proyeccion.Comprobable.ida_y_vuelta`)**: `estructuras.md` ("Proyección") dice que una proyección con pérdida se comprueba *"midiendo cuánto"* pierde y `fundamentos.md` (P2) exige volver a lo que la proyección conserva. Lean exige a **toda** proyección (`pierda o no`) `∀ g, p.entrar (p.salir g) g = g`, que es falso para cualquier vista o resumen con pérdida salvo que `entrar` ignore el texto y devuelva `g`.
- **`P2_Proyeccion.lean` (`Proyeccion.Pierde`)**: `estructuras.md` ("Proyección") dice *"qué conserva: todo, o una parte"*. `Proyeccion.Pierde` solo compara `g.hechos ≠ g'.hechos`, ignorando pérdidas en `nodos`, `relaciones` y `anclas`.
- **`P4_Accion.lean` (`Efecto`, `actuar_no_declara`)**: `fundamentos.md` (P4) dice *"si falta un modelo, se detecta y se corrige; si se mide el desorden, se puede ordenar"*, y `criterios.md` (P4) rechaza *"un sistema que solo avisa y nunca puede corregir"*. Lean reduce `Efecto` a `calcular | observar | proponer` (excluye *anclar* citado en su propia cabecera) y prohíbe en `actuar_no_declara` que una acción corrija o declare estados.
- **`P4_Accion.lean` (`Grafo.declaroA`)**: `fundamentos.md` (P4) dice que el autor de una acción *"es quien declaró la regla que la disparó"*. `Grafo.declaroA` toma el primer hecho declarado de `g.hechos.reverse.find?`, sin comprobar si la regla fue retirada después ni si otra declaración posterior la sustituyó.
- **`P5_Tipos.lean` (`Modelo`, `lo_que_sobra_entro`)**: `README.md` ("Adentro") y `estructuras.md` ("Modelo") dicen que un modelo *"es un nodo, con sus relaciones"*, *"dice qué tomar al entrar"* y *"lo que sobra entra igual"* al grafo. En Lean `Modelo` es una `List String` suelta fuera de `Grafo` y `lo_que_sobra_entro` solo prueba pertenencia a una lista externa.
- **`P7_Sosten.lean` (`Grafo.enDuda`)**: `fundamentos.md` (P7) dice *"algo puede sostenerse por otro lado"*. Lean define `enDuda` como `∃ a, Alcanza ... ∧ movido ...`, poniendo el nodo en duda apenas un apoyo se mueve aunque conserve otro apoyo firme. Además `movido` y `enDuda` solo miran `Sujeto.nodo`, dejando fuera hechos sobre relaciones (`Sujeto.relacion`).
- **`P1_Relaciones.lean` (`Grafo.mismaQue`)**: `fundamentos.md` (P1) dice *"Que dos cosas sean la misma es también una relación, que alguien declara"*. `Grafo.mismaQue` solo busca un registro en `g.relaciones` sin exigir ningún hecho `.declarado`, ni comprobar que la relación no esté `.retirado`, ni reflejar simetría.
- **`Operaciones.lean` (`Grafo.anclar`, `Grafo.reanclar`)**: `README.md` ("Afuera, y los sensores") dice que el ancla recuerda *"el contenido de la parte y una huella; y recuerda dónde lo vio"*. `Ancla` no guarda contenido y `anclar`/`reanclar` graban `dice := .texto donde` (la ubicación, no el contenido). Además `reanclar` no exige `n ∈ g.nodos`, por lo que rompe `Grafo.Bien`.
- **`Basico.lean` (`Hecho`) y `P6_Autoria.lean` (`Hecho.autoriaBien`)**: `estructuras.md` ("Hecho") exige *"en qué se apoya, si se apoya en algo"* y el **papel** (`observación`, `requisito`, `decisión`), ausentes en `Hecho`. `Hecho.autoriaBien` además permite que `.persona` firme un hecho `.calculado` (usado luego por `P4_Accion`), y `reanclar` no guarda el motivo que exige `criterios.md` (P6: *"quién lo hizo ni por qué"*).

## 2. Vacío o tramposo

- **`P2_Proyeccion.lean` (`Proyeccion.identidad_exacta`)**: prueba el contrato sobre `T = Grafo` con `salir := id` y `entrar := fun t _ => t`. No demuestra nada sobre proyectar a texto y volver; además `ida_y_vuelta` lo cumple cualquier función que ignore su texto `t`.
- **`P1_Relaciones.lean` (`solo_relacionar_relaciona`, `stores_distintos`)**: `solo_relacionar_relaciona` solo verifica por `simp` que 10 funciones no tocan el campo `relaciones`; `stores_distintos` es inyectividad trivial de un campo de `structure` desconectada de `Grafo`.
- **`P8_Consulta.lean`**: `noHay_no_es_noSeMiro` compara dos constructores distintos de `Alcance`; `resolver_no_elige` es `rfl` sobre pattern matching de lista sin leer el grafo ni nombres; `cruce_en_los_dos` y `cruce_alcance` repiten el `if/match` de `Eje.cruce`, el cual además es tramposo porque ante `(.parte _, .nada _)` descarta el `.nada` del segundo eje. El tipo `Grafo → Respuesta α` no prueba que consultar no cambie el estado en una implementación real: en Lean toda función pura carece de efectos por definición del lenguaje.
- **`Nivel2_Edicion.lean`**: `pedir_igual_por_toda_entrada` es `rfl` porque `pedir` ignora el argumento `_e : Entrada`; `pedir_rechazado_no_cambia` y `pedir_solo_comprobado` solo despliegan un `if`. Además `Partes K C := K → C` supone claves fijas ya alineadas, esquivando inserciones, borrados y reordenamientos de partes.
- **`P5_Tipos.lean` (`abierto_no_reclama`, `lo_que_sobra_entro`, `ejes_independientes`)**: `abierto_no_reclama` y `lo_que_sobra_entro` son trivialidades de `if false` y `List.mem_filter`. `ejes_independientes` solo prueba que filtrar por `tipoB` ignora `tipoA ≠ tipoB`, lo que vale incluso para dos etiquetas del mismo eje y no demuestra independencia entre jerarquía estructural y semántica.
- **`P7_NadaSeBorra.lean` (`limpiar_conserva_no_calculados`, `recalcular_idempotente`, `limpiar_y_recalcular`, `retirar_se_ve`)**: son identidades inmediatas de `List.filter` y de haber tipado `Calculo.derivar` como función pura de `List Hecho → List Hecho`.
- **`P3_Identidad.lean`**: casi todos los teoremas repiten `simp` sobre campos intactos. Faltan teoremas `*_bien` para `decir`, `retirar`, `notarCambio`, `reanclar`, `limpiarCalculados`, `recalcular` y `aceptar` (`reanclar` ni siquiera preserva `Grafo.Bien`).
- **`P7_Sosten.lean` (`cambio_baja`, `reanclar_deja_firme`, `cambio_es_local`)**: `reanclar_deja_firme` pide `ht` sobre *todos* los hechos del nodo (no solo cambios afuera) y depende de `<` estricto en `t`; si `notarCambio` ocurre en el mismo instante `t` que un ancla (`an.cuando = t`), `cambio_baja` no lo detecta.

## 3. Falta

- **`fundamentos.md` (P7, Doyle)**: *"dos apoyos solo cuentan como dos si son independientes: si los dos dependen de lo mismo, caen juntos"* y *"algo puede sostenerse por otro lado"*. `tieneApoyoFirme` está sin usar y no hay independencia de apoyos.
- **`fundamentos.md` (P5) / `estructuras.md` ("Hecho")**: papel del hecho (`observación`, `requisito`, `decisión`) y qué ocurre cuando un requisito deja de calzar frente a una observación.
- **`estructuras.md` ("Nodo", etapas)**: operaciones **juntar** (reunir anclajes equivalentes) y **sintetizar** (nodos de significado con una afirmación compartida entre varios anclajes).
- **`estructuras.md` ("Modelo", "Ontología") / `fundamentos.md` (P5)**: variación, especialización, herencia y composición de modelos, y la ontología (clases, relaciones válidas, cardinalidad, hallazgos).
- **`fundamentos.md` (P5) / `README.md` ("Muchos ejes, y el cruce")**: *"cada cosa se dice una vez, en su eje, y lo que hace falta para un caso concreto está en el cruce"* (hoy solo está `Eje.cruce` sin unicidad ni cruce de fuentes ancladas).
- **`README.md` ("Cuando el afuera se mueve")**: *"De una zona se puede decir cuánta certeza tiene y cuánto desorden acumuló, y es en las movidas donde aparecen las contradicciones y los errores."* Sin traducción.
- **`criterios.md` (P1, P2)**: enlaces escritos dentro de un texto entrando al mismo grafo de relaciones; granularidad de destino (documento vs función vs valor); entrada común de código y documentos.
- **`criterios.md` (P4, Nivel 2)**: que las reglas vivan dentro del grafo y no como función opaca externa (`comprueba : Grafo → Bool` en `Nivel2_Edicion.pedir`), y que toda operación sea explícita en lugar de `cambio : Grafo → Grafo` arbitrario.
- **`fundamentos.md` (P8)**: aplicar `Respuesta`/`Alcance` también a las consultas internas del grafo (`enDuda`, `mismaQue`, `retirado`), no solo a `Eje` externo.

## 4. Sobra

- **`Operaciones.lean` (`Calculo.derivar : List Hecho → List Hecho`)**: restringir todo cálculo a leer solo `List Hecho` (sin acceso a `nodos`, `relaciones` ni `anclas`) es inventado en Lean y contradice al propio `P7_Sosten.enDuda`.
- **`Operaciones.lean` (`Grafo.aceptar` / `Grafo.descartar` / `Grafo.decir` sin guardas)**: `aceptar` permite aceptar un `Hecho` que ni está en `g.hechos`; `descartar` exige igualdad exacta de todos los campos (`x == h`, incluido `cuando`); `decir` permite inyectar hechos con autoría inválida.
- **`P4_Accion.lean` (`Efecto`, `Grafo.declaroA`)**: fijar tres efectos cerrados sacados de un doc sin aprobar (`hooks.md`), inventar que el dueño de una regla es el primer hecho en `g.hechos.reverse` y prohibir efectos que modifiquen estados.
- **`Basico.lean` (`Dicho`, `Nat` para `huella`/`cuando`, `String` para `donde`/`regla`)**: codificación concreta innecesaria; `Dicho.texto` no contiene contenido observado cuando `anclar` guarda `donde`.
- **`Nivel2_Edicion.lean` (`Entrada.cli | .mcp | .http | .web`)**: enumera transportes concretos de implementación ausentes de `fundamentos.md`, `README.md` y `estructuras.md`.
- **`P8_Consulta.lean` (`Alcance.todo | .parte | .nada` con regla de `cruce`)**: taxonomía tripartita y regla asimétrica de mezcla inventadas en Lean; el spec solo distingue `"no hay"` de `"no se miró"` y decir hasta dónde se miró.

## 5. Decisiones tomadas en silencio que le tocan a JP

- **Quién firma hechos de una acción (`P4_Accion.lean`)**: eligió que firme quien declaró la regla en lugar de `Autor.calculo` con enlace a la regla.
- **Si las acciones pueden declarar/corregir estados (`P4_Accion.lean`)**: bloqueó por tipo que una acción declare o corrija estados del grafo (`actuar_no_declara`).
- **Qué pasa con reglas que fallan al editar (`Nivel2_Edicion.lean`)**: `pedir` **bloquea** la escritura que no pasa `comprueba`, frente a la idea de no impedir hechos y mostrar hallazgos (`estructuras.md` "Ontología", A9 en `README`).
- **Reloj único y regla de ancla vigente (`P7_Sosten.lean`)**: asumió `Nat` global, `<` estricto (`an.cuando < h.cuando`), y que vale la unión de todas las anclas por fecha sin distinguir ancla activa vs histórica.
- **Propagación bajo apoyos múltiples y ciclos (`P7_Sosten.lean`)**: asumió que un solo apoyo movido basta para poner en duda aunque haya otro firme, y dejó pasar ciclos en `Alcanza`.
- **Nodos y relaciones retiradas (`Basico.lean`, `P7_NadaSeBorra.lean`, `P7_Sosten.lean`)**: dejó que relaciones, anclas, `mismaQue`, `enDuda` y `actuar` sigan operando sobre sujetos `.retirado`.
- **Equiparar `persona` y `agente` (`P6_Autoria.lean`)**: permitió a cualquier `agente` retirar y aceptar propuestas igual que a una `persona`.
- **Fusión automática si `mio = suyo` (`Nivel2_Edicion.lean`)**: eligió claves fijas `K → C` y resolución silenciosa cuando ambos lados hacen el mismo cambio.

## 6. Los puntos `Abierto`

- **Exactitud de la proyección original (`P2_Proyeccion`)**: bien planteado. Respuesta: en proyección de vuelta hacia fuente autorada, exacta byte a byte salvo en lo editado; en vistas generadas, igualdad sobre lo conservado.
- **Autor de lo que calcula una regla (`P4_Accion`)**: bien planteado. Respuesta: firma `Autor.calculo` (o la acción) y enlaza por procedencia con la regla y quien la declaró; si firma la persona directo, se confunde cálculo con decisión humana.
- **Acciones de una regla retirada (`P4_Accion`)**: bien planteado. Respuesta: deja de dispararse; los hechos previos no se borran (P7) pero quedan sin sostén activo.
- **Hooks: disparador, condición y puertas (`P4_Accion`)**: mal acotado en P4; pertenece a nivel 2/3, con efecto limitado a observar/calcular/proponer salvo transiciones de máquina declarada.
- **Variación, herencia y composición (`P5_Tipos`)**: bien listado pero es nivel 3; en el núcleo basta admitir nodos sin modelo y comprobar modelos declarados como hallazgos.
- **Ontología del grafo (`P5_Tipos`)**: bien planteado. Respuesta: dominio, rango y cardinalidad comprueban y reportan hallazgos sin inventar hechos en silencio ni bloquear la entrada.
- **Papel de un hecho (`P5_Tipos`)**: bien planteado (aunque corresponde más a P6/P7). Respuesta: distingue si ante una discrepancia queda en duda la nota (`observación`), falla la fuente (`requisito`) o entra en revisión la postura (`decisión`).
- **Otro apoyo firme (`P7_Sosten`)**: bien planteado y urgente. Respuesta: si conserva un apoyo independiente y firme, sigue sostenido (en grado parcial/con aviso del apoyo caído, no sin sostén).
- **Ciclos en apoyos (`P7_Sosten`)**: bien planteado. Respuesta: un ciclo sin base externa firme no sostiene nada y debe marcarse como error/sin fundamento, no propagar como válido.
- **Reformatear una función (`P7_Sosten`)**: bien planteado. Respuesta: lo decide la regla de lectura del ancla (`Ancla.regla`): si observa estructura normalizada sin formato, no pone en duda; si observa texto literal, sí.
- **Valor actual con varias observaciones (`Nivel2_Edicion`)**: bien planteado. Respuesta: manda el ancla vigente más reciente en orden causal explícito (no solo un timestamp `Nat`); si hay observaciones concurrentes sin orden, se muestra conflicto.
- **Atomicidad grafo/archivo y resolución de choques (`Nivel2_Edicion`)**: bien planteado. Respuesta: solo el grafo es atómico; el archivo se actualiza con verificación de base vista y ante choque nadie gana en silencio (decide quien edita).
- **Huecos de `lean/README.md` sin bloque propio en `.lean` (juntar/sintetizar, anclar partes anidadas, reconocer al volver)**: bien señalados. Respuesta: juntar/sintetizar se propone por máquina y se declara por persona/agente; anclar un contenedor crea un nodo para lo marcado sin explotar subpartes no marcadas; reconocer tras movimiento es sugerencia del sensor confirmada por anclaje nuevo declarado.
