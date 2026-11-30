# Revisión de concilio — etapa 1, segunda vuelta (agy)

Revisión de la segunda versión en `docs/spec/lean/` tras compilar con `lake build` (30 jobs, sin errores).

## 1. Qué se corrigió, qué quedó a medias y qué sigue sin corregir

### Bien corregido
- **Conjunto cerrado y bien formado (`Operaciones.lean`, `Pasos.lean`)**: `Op` cierra las operaciones; `paso_bien` y `pasos_bien` cubren todas (incluido `reanclar`), y el reloj `g.reloj` evita fechas arbitrarias del llamador.
- **Anclas con contenido, motivo y sensor (`Basico.lean`, `Operaciones.lean`, `P3_Identidad.lean`)**: `Ancla` guarda `contenido`, `Dicho` distingue `.visto` y `.reanclado motivo`, y `notarCambio` exige ancla vigente con huella distinta (`sin_ancla_no_siente`, `misma_huella_no_es_cambio`).
- **Relaciones declaradas y autoría como invariante (`P1_Relaciones.lean`, `P6_Autoria.lean`)**: `relacionar` exige autor no cálculo y deja `.declarado .existe`; `paso_relsDeclaradas` y `paso_autoria` se prueban sobre todo `Op`.
- **Retiro como caída de apoyo (`P7_Sosten.lean`)**: `caido` incluye `retirado`, y `seApoya` / `mismaQue` exigen relación no retirada.
- **Cruce simétrico y consulta honesta (`P8_Consulta.lean`)**: `Alcance.junta` ya no descarta `.nada` tras `.parte`, y `Consulta.Honesta` impide devolver vacío sin haber mirado todo.
- **Limpieza de piezas triviales sueltas**: salieron `Modelo` como `List String`, `Direccion` suelta y el parámetro `_e : Entrada` en `pedir`.

### A medias
- **`P2_Proyeccion.lean` (`Proyeccion.Comprobable`)**: agregó `leer` y `perdida` (ya no basta ignorar el texto al leer), pero **sigue exigiendo `ida_y_vuelta : ∀ g, p.entrar (p.salir g) g = g` en `Comprobable` ("pierda o no")**. Para cualquier proyección con pérdida eso sigue siendo falso salvo que `entrar` ignore el texto y devuelva `g`. Además `Proyeccion.identidad` sigue usando `T = Grafo` y `entrar := fun t _ => t`.
- **`P4_Accion.lean` (`actuar`, `creador`)**: ya comprueba `¬ g.retirado (.nodo regla)` y usa `creador`, pero `Efecto` y `actuar_no_declara` siguen impidiendo que el sistema corrija o declare algo, y `Grafo.creador` solo busca `.dice == .existe` sin validar autor ni sucesión de reglas.
- **`P7_Sosten.lean` (`enDuda`, `movido`)**: ya contempla nodos retirados, pero **`Sujeto.relacion` sigue fuera de `movido`, `caido` y `enDuda`** (un hecho sobre una relación no propaga duda ni tiene ancla).
- **`Nivel2_Edicion.lean` (`pedir`, `fusionar`)**: `pedir` ya usa `op : Op` cerrado, pero `comprueba : Grafo → Bool` sigue siendo una función externa fuera del grafo (como dice su propio `Abierto`) y `fusionar` sigue suponiendo claves fijas `Partes K C := K → C`.

### Sin corregir
- **`Basico.lean` (`Hecho`)**: sigue sin campo para el **papel** del hecho (`observación`, `requisito`, `decisión`) ni para el enlace de apoyos de cada hecho.
- **`P5_Tipos.lean` (`relacionar_no_toca_otro_tipo`)**: sigue probando solo `tipoA ≠ tipoB` en un filtro, que vale también para dos tipos del mismo eje y no distingue estructura de significado.
- **`P6_Autoria.lean` (`Hecho.autoriaBien`)**: sigue permitiendo que una `.persona` firme `.calculado` y que un `.calculo` firme `.observado`.
- **`P7_NadaSeBorra.lean` / `Operaciones.lean` (`descartar`, `aceptar`)**: `descartar` sigue borrando por igualdad exacta `x == h` (incluyendo `cuando` y `autor`) sin comprobar nada, y `aceptar` no enlaza con la propuesta original ni impide volver a aceptarla o descartarla después.

## 2. Defectos nuevos introducidos por la reescritura

- **Operaciones fallidas que mutan `siguiente` y `reloj` (`Operaciones.lean`, `Grafo.aplicar`)**: cuando `OpSuma.delta` devuelve `.nada` porque no cumple su guard (p. ej. `anclar` con un cálculo, `relacionar` con un nodo inexistente, `notarCambio` con la misma huella), `Grafo.aplicar` **igualmente incrementa `g.siguiente + 1` y `g.reloj + 1`**. También avanzan `reloj` en `descartar` aunque `h` no exista. Contradice *"una operación que no cumple su condición no hace nada"* (`Operaciones.lean` l.15).
- **Hipótesis `hunica` que trivializa `misma_retirada_no_vale` (`P1_Relaciones.lean` l.125)**: exige que solo exista *una* relación con `(misma, a, b)`. Pero `OpSuma.relacionar` **no impide duplicar relaciones** con los mismos `(tipo, origen, destino)` y distinto `ident`; si existen dos y se retira una, `mismaQue` sigue siendo cierto.
- **`actuar .observar` crea hechos `.observado` sin ancla (`Operaciones.lean` l.130)**: una regla puede ejecutar `actuar regla .observar s t` sobre cualquier nodo (aunque no tenga ancla) y el hecho sale marcado `.observado`, violando P3 (*"sldb siente del afuera solo lo que tiene sensor"*).
- **Faltan guards de no-retirado y duplicación en `OpSuma.delta` (`Operaciones.lean`)**: `notarCambio` compara siempre con `an.huella` y no impide repetir el mismo `.cambio`, ni exige que el nodo no esté `.retirado`; `reanclar` tampoco exige que el nodo no esté `.retirado` ni que tuviera un ancla previa; `relacionar`, `decir` y `retirar` operan sin restricción sobre nodos o relaciones ya retirados.
- **`aceptar` no cierra la propuesta (`P6_Autoria.lean`, `Operaciones.lean`)**: tras `aceptar au h`, `h` sigue en `g.hechos` con `.como = .propuesto`, de modo que el mismo `h` se puede volver a aceptar múltiples veces o borrar después con `descartar`.
- **`exacta_entra` vacía el grafo previo y `perdida` no mide cuánto (`P2_Proyeccion.lean`)**: `exacta_entra` demuestra `p.entrar t g = p.leer t`, es decir, obliga a que `entrar` ignore todo lo que ya había en `g` (como un segundo documento no proyectado en `t`). Y `perdida : Grafo → Nat` solo pide `p.perdida g = 0 ↔ p.conserva g = g`, por lo que `fun _ => 1` cumple el contrato para cualquier pérdida.
- **`Grafo.paso .recalcular` pisa lo calculado por otros cálculos (`Operaciones.lean` l.166)**: usa `c.derivar g.limpio ++ g.noCalculados`, borrando en bloque los hechos de cualquier otro `Calculo` previo. Además `Calculo.no_mira_calculados` exige como campo de estructura justo la independencia que `derivar_de_limpio` y `recalcular_idempotente` luego "prueban".
- **`cambio_es_local` perdió el `↔` (`P7_Sosten.lean` l.135)**: en esta versión solo prueba una dirección (`enDuda'` → `enDuda`); no prueba `g.enDuda → g'.enDuda` cuando no hay camino a `a`, ni prueba localidad para `retirar`. Y `sin_camino_no_duda` (l.79) es solo pasar de `∀ a, caido → ¬Alcanza` a `¬∃ a, Alcanza ∧ caido`.
- **`Consulta.Honesta` recibe el `Grafo` completo (`P8_Consulta.lean` l.41)**: `cumple : Grafo → α → Prop` supone acceso omnisciente a todo `Grafo` y no restringe qué parte puede leer una consulta parcial; además `Eje.cruce` no elimina duplicados en `hallado`.
- **Pruebas repetitivas de `pedir` (`Nivel2_Edicion.lean`)**: `pedir_bien`, `pedir_autoria` y `pedir_firmes` repiten `split` sobre `if comprueba ...`, y `fusion_no_inventa` ni siquiera menciona `base k` porque en el código `mio k = base k` colapsa en `suyo k`.

## 3. Sobre las 13 decisiones pendientes

La lista está bien orientada y recoge casi todo lo expuesto en los archivos, pero **le faltan cuatro decisiones que el modelo tomó en silencio**:
- (a) si una `.persona` puede firmar `.calculado` y un `.calculo` puede firmar `.observado` (`P6_Autoria`);
- (b) si `aceptar` y `retirar` los puede hacer un `.agente` o solo una `.persona` (`Operaciones`, `P6_Autoria`);
- (c) si sobre un sujeto `.retirado` se puede seguir relacionando, reanclando o notando cambios (`Operaciones`, `P7_Sosten`);
- (d) si una regla general que falla al editar **bloquea** la escritura (`pedir` en `Nivel2_Edicion`) o solo deja hallazgos (la lista 10 solo pregunta por el modelo cerrado, no por reglas generales).

Respuesta en una línea a cada una de las 13 decisiones:
1. **¿La duda es del nodo o del hecho?** De cada hecho (aunque un ancla caiga en el nodo), porque un nodo puede sostener hechos distintos con apoyos distintos.
2. **¿Qué estado tiene algo con un apoyo caído y otro firme?** Sigue sostenido mientras conserve al menos un apoyo independiente firme, con aviso de qué apoyo cayó.
3. **¿Anclar de nuevo un apoyo limpia a quienes dependían de él?** No: reanclar limpia solo el apoyo movido; cada dependiente sigue en duda hasta que alguien lo revise.
4. **¿Un cálculo puede observar?** Sí (un sensor automático es un cálculo), siempre que registre con qué ancla y con qué regla observó.
5. **¿Una acción del sistema puede declarar?** No decisiones libres; solo observar, calcular, proponer o ejecutar transiciones ya autorizadas en una máquina declarada.
6. **¿Quién firma lo que calcula una regla?** Un cálculo (`Autor.calculo`) enlazado por procedencia a la regla y a quien la declaró, no la persona directo.
7. **¿Retirar es definitivo?** Sí como marca histórica de ese hecho/nodo; reponerlo en el grafo crea un registro o nodo nuevo con enlace al retirado.
8. **¿"Es la misma que" vale en los dos sentidos y se encadena?** Sí dentro de su alcance declarado (es una relación de equivalencia curada).
9. **¿Dos ediciones iguales sobre la misma parte chocan?** No: si ambos llegan exactamente al mismo valor desde la misma base, no hay desacuerdo que mostrar.
10. **Modelo cerrado: ¿lo que sobra se informa o no entra?** Entra al grafo y se informa como error/hallazgo, porque afuera manda el archivo y nada se descarta en silencio.
11. **¿Qué tan exacta es la proyección original?** Exacta byte a byte en lo ajeno para fuentes autoradas, y bajo la normalización declarada en proyecciones que la declaren.
12. **¿El núcleo conoce "retirado" y "cambió afuera"?** Sí, porque distinguir retiro y mutación externa es necesario para que valgan los principios 3 y 7.
13. **Limpieza de nodos sin apoyo contra "no se borra":** Solo se purgan propuestas descartadas o nodos cuya limpieza se pidió explícitamente, dejando constancia mínima de retiro.

## 4. Frases comprobables del spec traducibles hoy sin esperar decisiones

- **Conservar el historial de anclas en orden y no perder las anteriores (`estructuras.md`, "Ancla")**: *"Un nodo tiene anclas sucesivas en el tiempo."* Falta probar que ningún paso borra anclas previas y que `anclaVigente` devuelve la de mayor `cuando`.
- **La respuesta muestra en qué se apoya (`README.md`, "Adentro" y `fundamentos.md` P8)**: *"cada pregunta tenga una respuesta clara: qué se sabe, en qué se apoya y qué tan firme está."* `Respuesta` (`P8_Consulta.lean`) solo devuelve `hallado` y `alcance`; ya se puede agregar el apoyo (`seApoya`/`Alcanza`) sin esperar grados de certeza.
- **Localidad completa de `notarCambio` y de `retirar` (`README.md`, "Cuando el afuera se mueve")**: *"la mayor parte del grafo no tiene ningún camino desde la función y no se entera"* y *"la consecuencia baja como cualquier otro cambio"*. Falta el `↔` completo en `cambio_es_local` y el teorema análogo de localidad para `retirar`.
- **Relaciones sobre relaciones y tipos como nodos consultables (`estructuras.md`, "Relación")**: *"Tiene tipo, y el tipo es un nodo: se puede consultar y relacionar"* y *"se puede decir algo sobre ella"*. Ya existen `r.tipo ∈ g.nodos` y `Sujeto.relacion`, pero falta traducir que sobre el nodo tipo y sobre una relación se dicen hechos y relaciones.
- **Separación de `ida_y_vuelta` en `Proyeccion.Comprobable` frente a `Exacta` (`estructuras.md`, "Proyección")**: *"si es exacta, volviendo y comparando; si pierde algo, midiendo cuánto"*. En `Comprobable` con pérdida debe exigirse `p.conserva (p.entrar (p.salir g) g) = p.conserva g` (y no `= g`), reservando `= g` para `Exacta`, además de restaurar el campo `reglas` que exige el principio 2.
- **Toda interfaz invoca la misma operación y el cambio pasa por `pedir` (`criterios.md`, "Del nivel 2: editar")**: *"Todo lo que se puede hacer con sldb es una operación suya, y cada entrada solo la expone."* Falta modelar un mapa explícito `Entrada → Grafo → Op → Grafo` que fuerce pasar por `pedir` (no por `paso` directo) y probar la equivalencia entre entradas.
- **Rehacer cálculos conserva `nodos`, `relaciones`, `anclas` y `noCalculados` (`fundamentos.md` P7 / `README.md`)**: `limpiar_conserva` prueba esto para `limpiarCalculados`, pero `recalcular_conserva` solo prueba `noCalculados` y no los demás campos del grafo.
- **Dos stores con nombres independientes (`estructuras.md`, "Store")**: *"Un nombre vale dentro de su store. Dos nombres iguales en dos stores no son la misma cosa."* No depende de la sintaxis de nombres entre stores: basta modelar un par de grafos/stores con una tabla de nombres `(Store × String) → Option Ident` y probar que igual nombre en dos stores no implica equivalencia declarada.
