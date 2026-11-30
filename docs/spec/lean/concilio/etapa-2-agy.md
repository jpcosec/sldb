# Revisión de concilio, etapa 2 (agy)

---

## 1. Puertos (`puertos.md` / `Puertos.lean`)

### (1) Fronteras e imports

- **Qué hace que según `modulos.md` es de otro módulo o no le corresponde:**
  - `modulos.md` dice "No conoce nodos ni árboles", pero `PuertoSintaxis` entrega `Parte` con `padre : Option Nat` (forma de árbol) e invariante `Parte.dentro`.
  - `PuertoIdentidades` dice garantizar unicidad "en ese store" (`puertos.md`), cuando `store` es de `Grafo`.
  - `PuertoReloj` y `PuertoIdentidades` no figuran entre los externos de `modulos.md` ("git, el motor de base de datos, tree-sitter, el disco"); aquí modelan contadores internos del store disfrazados de puertos.
- **Qué le falta de lo que `modulos.md` (y otros módulos) le asignan:**
  - `puertos.md` dice ser "el único lugar que habla con lo que no es sldb", pero falta el puerto de **resumen/hash** (que `anclaje.md` y `Anclaje.lean` piden expresamente a Puertos) y el puerto para **ejecutar algo externo** (`hooks`, `accion.md`).
  - `PuertoMotor` solo tiene `leer`, `guardar`, `listar` clave-valor `String × String`; `modulos.md` dice que `Consulta` habla afuera con el motor de BD, pero Puertos no da consultas, índices ni `borrar`.
  - En `PuertoDisco` faltan `borrar` y `listar` rutas; en `PuertoGit`, si Puertos es el único que toca git, una librería que hace commit o merge no tiene puerto de escritura.
- **Imports (`Puertos.lean`):** no importa nada. Eso dice la verdad respecto de otros módulos del kernel, pero oculta que los seis sub-puertos tienen mundos separados (`MundoDisco`, `MundoGit`, etc.), cuando en la realidad escribir en disco cambia `PuertoGit.estado`.

### (2) Implementación tramposa

Probadas en Lean contra `Cumple`:
1. **`PuertoReloj` y `PuertoIdentidades` sobre mundo vacío (`Empty`)**: `Cumple` no exige `todo_afuera` ni `Nonempty W`, así que ambos contratos se cumplen vacuamente con `W = Empty` (e incluso integrados en `Puertos.Cumple`).
2. **`PuertoIdentidades` sin `todo_afuera`**: aunque `W` sea `Nat` (como `referencia`), como no hay `todo_afuera`, ningún mundo representa un store que ya usó ciertas identidades; una implementación que siempre arranca desde `0` cumple el contrato y repite identidades al reabrir el store.
3. **`PuertoGit` con motivo vacío y duplicados**: `enCommit_desconocido`, `cambiados_desconocido` y `PuertoSintaxis.no_soportado` aceptan `.noPude ""` (sin motivo). Además `cambiados_fiel` y `PuertoMotor.listar_fiel` solo usan `↔` con `∈`, permitiendo devolver rutas o claves repetidas (p. ej. `l ++ l`).
4. **`Puertos` con mundos desconectados**: un `Puertos` donde `disco.escribir` modifica `"a.md"` y `git.estado` sigue contestando `.limpio` cumple `Puertos.Cumple`.
5. **`Gramatica` con árbol roto**: `Parte.dentro` solo valida `desde ≤ hasta ≤ t.length`. Una `Gramatica` que devuelve `padre := some 999` (índice inexistente o ciclo) satisface `Gramatica`, y `PuertoSintaxis.referencia` lo acepta bajo `Cumple`.
- **Qué impide trampas peores:** en `Disco`, `Motor`, `Git` y `Sintaxis`, `todo_afuera` + `lee_lo_que_hay`/`escribe_fiel`/`analiza_fiel`/`cambiados_fiel` impiden mentir sobre el estado de un mundo individual; en `PuertoReloj` e `Identidades`, `avanza`/`no_vuelve` y `es_nueva`/`queda_usada`/`no_olvida` impiden repetir dentro de una misma corrida (`instantes_crecen`, `serie_sin_repetir`).

### (3) Lo que no se puede probar con un test

- **`todo_afuera`** en `PuertoDisco`, `PuertoMotor`, `PuertoGit` y `PuertoSintaxis`: cuantifica sobre infinitos mundos posibles (`Ruta → Lectura String`, `Commit → Option ...`) y en `PuertoSintaxis` sobre **toda función Lean `Gramaticas : String → Option Gramatica`**, incluyendo infinitas gramáticas arbitrarias no implementables por tree-sitter.
- **"Leer no cambia nada"**: en Lean no es una ley en `Cumple`, solo está en la firma de las funciones; en un motor real no se deduce del tipo sin inspeccionar efectos secundarios reales en disco/BD/git.
- **`PuertoReloj.Cumple` y `PuertoIdentidades.Cumple`**: `piso : W → Nat` y `usadas : W → List I` son proyecciones internas no observables desde la interfaz pública (`ahora` / `nueva`) ni acotadas con `todo_afuera`.
- **Leyes universales sobre motivos y claves/commits arbitrarios** (`enCommit_fiel`, `cambiados_fiel`, `listar_fiel`): solo comprobables sobre muestras finitas, nunca `∀`.

### (4) Spec contra Lean

- **Dice `puertos.md` y NO respalda `Puertos.lean`:**
  - Línea 34-35: "Toda lectura contesta una de tres cosas... (con el motivo). Toda escritura contesta listo o no pude (con el motivo)." → `Reloj.ahora` e `Identidades.nueva` no devuelven `Lectura`/`noPude`, y `.noPude ""` está permitido.
  - Línea 69: `analizar` entrega cada parte con "cuál la contiene". → `Parte.padre : Option Nat` no tiene invariante de índice válido ni de contención ni de ausencia de ciclos.
  - Línea 81 / 121: "una identidad que nunca se entregó en ese store". → `PuertoIdentidades` no tiene relación con ningún store ni `todo_afuera`.
  - Línea 110: "El mismo texto con el mismo lenguaje da las mismas partes." → `mismo_texto_mismo_arbol` en Lean exige además la **misma `Gramatica` `g`**, no solo el mismo nombre de lenguaje `l`.
- **Está en `Puertos.lean` y NO en `puertos.md`:**
  - `PuertoSintaxis.todo_afuera` exige soportar cualquier función `Gramaticas` (irrealizable).
  - `Disco` separa `negado : Ruta → Option String` (escritura) de `contenido : Ruta → Lectura String` (lectura), por lo que un archivo legible puede negar escritura y viceversa sin que `.md` lo explique.
  - `Parte.desde`/`hasta` usa `String.length` (caracteres Unicode en Lean, no bytes, aunque `Arboles.lean` dice que `String` hace de bytes).

### (5) Decisiones tomadas sin decirlo

- Omitir `todo_afuera` y `Nonempty W` en `PuertoReloj` y `PuertoIdentidades`.
- Permitir `motivo = ""` en `Lectura.noPude` y `Escritura.noPude`, y dejar existencial (`∃ m`) el motivo en `enCommit_desconocido`, `cambiados_desconocido` y `no_soportado`, pero exacto (`= m`) en `sin_git` y `leer_caido`.
- Usar `ta.lookup r ≠ tb.lookup r` en `PuertoGit.cambiados` (toma la primera aparición si hay rutas repetidas) y no exigir `Nodup` en `cambiados` ni `PuertoMotor.listar`.
- Modelar `PuertoMotor` sin `borrar` clave.
- Usar `List Parte` plana con `padre : Option Nat` y `String.length`.

---

## 2. Errores y hallazgos (`errores-y-hallazgos.md` / `Hallazgos.lean`)

### (1) Fronteras e imports

- **Qué hace que según `modulos.md` es de otro módulo:**
  - `modulos.md` asigna a `errores` el anillo `k0` (`Usa = 0`, solo vocabulario compartido). Pero `atender` ejecuta funciones de estado (`Reparacion.arregla : S → Option S`, comprueba `detecta` y `fuera s' = fuera s`), lo que es lógica de ejecución/caché, no vocabulario; además incluye `InformeDeLectura` y `junta_bien`, que corresponden a la interfaz de respuestas de `Consulta`.
- **Qué le falta de lo que `modulos.md` le asigna:**
  - `modulos.md`: "lo usa todo" / "Es el vocabulario con que cualquier módulo dice que algo falló o que algo cambió." En los otros ocho contratos en Lean, **nadie usa `Hallazgos`**: ninguno devuelve `Hallazgo`, `Informe` ni `InformeDeLectura`. Tampoco hay enlace específico para expresar "algo cambió".
- **Imports (`Hallazgos.lean`):** importa `SldbSpec.P8_Consulta` (que a su vez importa `SldbSpec.Basico`).
  - **Contradicción directa:** `docs/spec/lean/README.md` (línea 56) dice que `Hallazgos.lean` importa a **"nadie"** y `modulos.md` lo pone en `k0` con `Usa = 0`. En realidad depende transitivamente del modelo del grafo (`Basico.lean`).

### (2) Implementación tramposa

Probadas en Lean contra `Cumple` (y `Honesta` / `Bien`):
1. **`clasificar` que esconde fallas internas y vuelve reparable lo de afuera:** `sigue_politica` deja libres los dos casos donde actúan `piso` o `solo_rehacible`:
   - Si `pol e.estado = .reparable a` y `e.rehacible = false` (por ejemplo, datos declarados rotos, origen `.adentro`), `solo_rehacible` solo prohíbe devolver `.reparable`; una implementación tramposa devuelve **`.esperado none`** en lugar de `.error a`, silenciando el error para que `frena` devuelva `false`.
   - Si `e.origen = .estadoDeAfuera`, `e.rehacible = true` y `pol e.estado = .error c`, `piso` solo prohíbe `.error`; puede devolver **`.reparable c`**, invitando a `atender` a tocar cosas por un estado externo.
   - Si `e.origen = .estadoDeAfuera` y `e.rehacible = false`, puede devolver `.esperado (some ⟨"inventado", ...⟩)`.
   - *Qué lo impide en parte:* `piso` impide `.error` afuera; `solo_rehacible` impide `.reparable` si `rehacible = false`; `sigue_politica` impide mentir fuera de esos dos casos. Pero ninguno fija qué debe devolver cuando un límite corrige a la política.
2. **`atender` que borra `que` y `noMirado` en reparables:** `atender_conserva` solo exige conservar `codigo`, `sujeto` y `origen` (omitió `que` y `noMirado`!). Cuando `h` es `.reparable a`, `atender_solo_reparables` no aplica, y `atender_repara`/`atender_falla` solo miran `.1` y `.2.detalle`: así un `atender` tramposo borra `noMirado := none` y `que := ""` y cumple `Cumple`.
3. **`juntar` que duplica e invierte hallazgos:** `juntar_hallazgos` usa `↔` sobre `∈`, así que devolver `hs.reverse ++ hs.reverse` cumple `Cumple`.
4. **`Informada` vaga y `InformeDeLectura` con error:** una `Informada` que siempre devuelve `(s, ⟨.noHaciaFalta, []⟩)` cumple `Informada.Honesta` (no hace nada); un `InformeDeLectura` con `alcance = .todo` y un hallazgo `.error` con `noMirado = none` cumple `InformeDeLectura.Bien`.

### (3) Lo que no se puede probar con un test

- **`clasificar` (`conserva`, `piso`, `solo_rehacible`, `sigue_politica`)**: cuantifican sobre **todo tipo `E : Type`** y toda función `Politica E`; un test solo cubre tipos de estado concretos de `sldb` o `kimun`.
- **`atender` (`atender_repara`, `atender_falla`, `atender_solo_reparables`, `atender_conserva`)**: cuantifican sobre **todos** `S F : Type`, `[DecidableEq F]`, `fuera : S → F` y `Reparacion S`; además la hipótesis `¬ ∃ s', r.sirve fuera s s'` de `atender_falla` compara estados arbitrarios `S` y proyecciones `fuera` arbitrarias que no existen como operación fija del motor real.
- **`Informada.Honesta.todo_o_nada`**: exige igualdad exacta `(f s).1 = s` de todo el estado interno `S` (incluyendo caché), que en un motor real no es observable si solo se compara `G.ver`.

### (4) Spec contra Lean

- **Dice `errores-y-hallazgos.md` y NO respalda `Hallazgos.lean`:**
  - Línea 32: "De nadie." → `Hallazgos.lean` importa `P8_Consulta` (y por él `Basico`).
  - Línea 75 / 129: `juntar` entrega "el resultado de cada una, en orden, y todos los hallazgos" / "No pierde ni inventa". → `juntar_hallazgos` permite duplicar y reordenar hallazgos.
  - Línea 139: bajo `Atender.` dice "No cambia de qué se habla" (que en `Clasificar` incluye `qué pasó` y `lo no mirado`). → `atender_conserva` olvida `que` y `noMirado`.
  - Línea 41-43 / 57: aunque exige texto no vacío para cómo se repara, `codigo`, `sujeto`, `que` y `noMirado` en Lean aceptan `""`.
  - Línea 163: afirma descartar "la que deja el estado a medio arreglar; la que acepta un arreglo que tocó algo que no es caché; la que calla que falló", pero ningún teorema de `Hallazgos.lean` demuestra esos descartes (ni `atender_solo_reparables` tiene teorema de descarte).
- **Está en `Hallazgos.lean` y NO calza con `errores-y-hallazgos.md`:**
  - `Informe.Bien`, `Informada.Honesta` e `InformeDeLectura.Bien` están fuera de `ModuloHallazgos` y `ModuloHallazgos.Cumple`: cumplir `ModuloHallazgos.Cumple` no obliga a ninguna operación ni lectura a entregar informes bien hechos.

### (5) Decisiones tomadas sin decirlo

- Permitir que `reparable` con `rehacible = false` se convierta en `esperado` (y `.error` afuera con `rehacible = true` en `reparable`) al dejar libre la salida cuando actúan los límites en `sigue_politica`.
- No conservar `que` ni `noMirado` en `atender_conserva`.
- No exigir orden ni multiplicidad en `juntar.hallazgos`.
- Permitir que `Informada.Honesta` con resultado `noHaciaFalta` o `seHizo` lleve hallazgos `esperado`/`reparable`, y exigir `=` en `S` completo en vez de en lo observable.
- Permitir `""` en `codigo`, `sujeto`, `que` y `noMirado`.
- Tratar `atender` cuando `r.detecta s = false` y `r.arregla s = none` como fallo (`.error a`).

---

## 3. Grafo (`grafo.md` / `Grafo.lean`)

### (1) Fronteras e imports

- **Qué hace que según `modulos.md` (y `grafo.md`) es de otro módulo:**
  - `modulos.md`: "No conoce fuentes ni árboles", `grafo.md`: "Un ancla, para él, es un dato que guarda." Pero el modelo que `Grafo.lean` refina (`Operaciones.lean`) interpreta anclas en `OpSuma.notarCambio` (mira `anclaVigente` y decide por `huella ≠ some an.huella`, que es lógica de **Anclaje**), y `Basico.lean` tipa `Dicho.visto`, `Dicho.cambio`, `Dicho.reanclado`.
  - `OpSuma.actuar` busca `g.creador regla` (en hechos `.existe` declarados), chequea `¬ g.retirado (.nodo regla)` y genera un hecho `.propuesto`, incorporando la lógica de ejecución de reglas de **Acción**.
- **Qué le falta de lo que `modulos.md` (y `grafo.md`) le asignan:**
  - `modulos.md`: "dentro de un store" y "Depende de: Puertos (guardar y leer, la identidad nueva, el reloj)". `Grafo.lean` **no tiene concepto de store**, no persiste ni lee en `PuertoMotor`, y **duplica** `PuertoReloj` y `PuertoIdentidades` con `reloj` y `siguiente` internos que avanzan `+ 1`.
  - `modulos.md`: "Entrega: crear, leer, cambiar y declarar retirado", y `grafo.md`: "Y una forma de leerlo: como grafo del modelo." `ModuloGrafo` no expone ninguna operación executable de **leer** (`ver` es una función pura de especificación sin `Lectura` ni error de BD).
  - `grafo.md`: "Una operación que no cumple su condición no hace nada. Informarlo como hallazgo es de quien la expone." `ModuloGrafo.paso : S → Op → S` no devuelve si la operación se hizo o no cumplió su condición; quien llama no puede distinguirlo sin comparar grafos o re-evaluar precondiciones.
  - `grafo.md`: "con su identidad, su autor y **su origen**". En `Hecho` solo hay `como`, `autor` y `cuando`; falta el origen (ni enlace al ancla ni a la regla que disparó el hecho).
- **Imports (`Grafo.lean`):** importa `Pasos`, `P1_Relaciones`, `P3_Identidad`, `P6_Autoria`, `P7_NadaSeBorra`.
  - **No dice la verdad sobre Puertos:** según `modulos.md` y `grafo.md`, Grafo depende de `Puertos`, pero `Grafo.lean` ni lo importa ni lo toma como parámetro. Tampoco importa `P5_Tipos` (`anclar_sin_tipos`) ni `P4_Accion`.

### (2) Implementación tramposa

En `ModuloGrafo.Cumple`, `ver_desde_vacio` fija `m.ver (m.pasos m.vacio ops) = Grafo.vacio.pasos ops`, así que **`nace_vacio` y `fiel` impiden** inventar nodos, borrar firmes o falsificar autores *dentro de lo que `ver` proyecta*. Sin embargo, probadas en Lean contra `Cumple`:
1. **`grafoVolatil` (`S := Grafo × Bool`) con estado de falla oculto y cero persistencia:** guarda un `Bool` de error de escritura que `ver` ignora (`ver := Prod.fst`) y nunca habla con ningún `PuertoMotor`; satisface `Cumple` al 100% aunque pierda todo o oculte fallos de persistencia.
2. **`grafoLog` (`S := List Op`)**: no materializa nodos, índices ni BD; solo acumula la lista de `Op` y delega todo el trabajo a `ver := Grafo.vacio.pasos`. Cumple `ModuloGrafo.Cumple` sin implementar ningún almacenamiento ni lectura eficiente.
- Además, `fiel` es **demasiado rígida hacia lo real**: si una implementación usara `PuertoIdentidades` (IDs no consecutivos o UUIDs) o `PuertoReloj` (reloj que avanza más de `1` por paso) o tablas sin orden de lista, **no puede cumplir `fiel`** salvo que su `ver` renumere artificialmente identidades y relojes a `0, 1, 2...` y ordene listas en orden de inserción (caso en el cual los `Ident` que ve `Grafo.ver` no coinciden con los reales).

### (3) Lo que no se puede probar con un test

- **`Op.recalcular (c : Calculo)` en `fiel`**: `Calculo` lleva una función Lean arbitraria `derivar : Grafo → List Hecho` con pruebas (`solo_calculados`, `no_mira_calculados`, `de_algo`, `por_calculo`). No se puede serializar una función Lean arbitraria para correrla en `kimun` o `sldb`.
- **Igualdad estructural exacta de `Grafo` (`=`) en `fiel` y `nace_vacio`**: comparar `List Ident`, `List Relacion`, `List Hecho`, `List Ancla`, `siguiente = g.siguiente + 1` y `reloj = g.reloj + 1` falla en cualquier motor real que use reloj de puerto, IDs no secuenciales o almacenamiento sin orden de lista, a menos que la función de lectura `ver` fabrique esos números y órdenes sintéticos.
- **`fiel : ∀ s op` sobre estados no alcanzables**: cuantifica sobre todo `s : S`, no solo estados alcanzables desde `vacio`.

### (4) Spec contra Lean

- **Dice `grafo.md` y NO respalda `Grafo.lean`:**
  - Línea 20: "Solo de Puertos (guardar y leer, la identidad nueva, el reloj)." → No hay parámetro ni import de `Puertos`.
  - Línea 44: "una forma de leerlo: como grafo del modelo." → `ModuloGrafo` no tiene operación `leer` (solo la función de especificación `ver`).
  - Línea 58: en "Qué garantiza" lista **"Borrar lo calculado y rehacerlo da lo mismo."** → `Grafo.lean` **no incluye ese teorema** para `ModuloGrafo` (solo hereda 5 teoremas: bien formado, autoría, rels declaradas, no quita nodos, no quita firmes; tampoco hereda `paso_a_lo_mas_un_nodo`, `anclar_un_nodo`, ni `calculo_no_declara`).
- **Dice `Grafo.lean` y NO está en `grafo.md`:**
  - Línea 43: `nace_vacio` dice "ni nodos, ni clases, ni tipos de relación" (`Grafo` no tiene clases ni tipos de relación como campos; `grafo.md` dice solo "Un store nuevo no trae nada").

### (5) Decisiones tomadas sin decirlo

- Avanzar `siguiente := g.siguiente + 1` en **toda** `OpSuma` con hechos aunque no cree nodo ni relación (`decir`, `retirar`, `notarCambio`, `aceptar`, `actuar`, `reanclar` gastan identidades).
- Avanzar `reloj := g.reloj + 1` en `descartar`, `limpiarCalculados` y `recalcular` incluso si `limpiarCalculados` no borra nada.
- Fijar la igualdad por listas en orden exacto de inserción al frente (`d.nodos ++ g.nodos`).
- Hacer `ModuloGrafo.paso` silenciosa (sin retorno de `Informe`, ni booleano de éxito, ni falla `noPude`).

---

## 4. El conjunto de los nueve contratos

### (6) ¿Los nueve contratos calzan entre sí?

**No.** Están desarrollados como islas que aún no encajan:

1. **Tipos duplicados:**
   - **"Hay, no hay, no pude"**: `Puertos.Lectura α` (`hay | noHay | noPude motivo`), `Anclaje.Leido` (`texto | noEsta | fallo`, sin motivo) y `Anclaje.Hallada` (`una | ninguna | noSePudo`).
   - **Falla / "no se pudo mirar" fuera de `Hallazgos`**: `Lectura.noPude`, `Escritura.noPude`, `Anclaje.Comprobacion.noSePudo`, `Proyeccion.Edicion.noSePudo`, `Consulta.Evaluacion.noSeMiro`, `Sosten.Dictamen.noSeMiro` replican por separado lo que `Hallazgos.Hallazgo` + `Alcance` ya modelan.
   - **Reloj e Identidades**: `PuertoReloj` y `PuertoIdentidades W I` en `Puertos.lean` frente a `Ident := Nat`, `siguiente` y `reloj` internos de `Basico.lean`/`Operaciones.lean`.
   - **Partes de sintaxis**: `Puertos.Parte` (lista plana con `padre : Option Nat`) frente al parámetro abstracto `P` de `ModuloArboles A P D`.
   - **Fidelidad de respuestas**: `P8_Consulta.Consulta.Honesta` frente a `Sosten.Respuesta.Fiel` (redefine los mismos 3 campos).
   - **Ubicar una parte**: `Anclaje.hallar` frente a `Proyeccion.ubicar` (casi el mismo código, con tipos de retorno distintos).

2. **Operaciones que dos módulos definen distinto:**
   - **Reanclar**: `Anclaje.reanclar` abre la fuente y resuelve el `donde` (`hallar`) antes de emitir `OpSuma.reanclar`; `Proyeccion.reanclaje` (en `editar`) emite `OpSuma.reanclar` directamente con el texto `nuevo` escrito, sin re-leer ni verificar la dirección después del reemplazo.
   - **Detectar cambio en un ancla**: `Anclaje.comprobar` compara lo observado por la regla (`r c ≠ r an.contenido`); `Grafo` (`OpSuma.notarCambio`) filtra por huella (`huella ≠ some an.huella`), descartando en silencio un cambio real si la huella coincide.
   - **Evaluar condición**: `Consulta` ofrece `ModuloConsulta.evaluar` devolviendo `S × Evaluacion`; `Accion.Cumple` ni siquiera llama a `C.evaluar` ni a `C.preguntar`, solo consulta `C.listo` y `R.consulta.modelo` directo sobre `G.ver s`.
   - **Leer fuente**: `Puertos.PuertoDisco.leer` retorna `Lectura String` sobre `W`; `Anclaje`/`Proyeccion` reciben `Afuera := String → Leido` (sin `W` ni `motivo`).

3. **Algo que un módulo necesita y ninguno entrega:**
   - **Función de resumen (`String → Nat`)**: la piden `Anclaje` y `Proyeccion` en `Entorno.resumen` ("De Puertos"), pero `Puertos` no la entrega.
   - **Parseo de `"donde"` (`lugar`) y registro de reglas de lectura (`reglas`)**: `Anclaje` y `Proyeccion` los reciben en `Entorno D` sin módulo dueño.
   - **Puente `PuertoSintaxis` ↔ `ModuloArboles`** y **puente `PuertoDisco`/`PuertoMotor`/`PuertoReloj`/`PuertoIdentidades` ↔ `ModuloGrafo`**: ninguno de los contratos que dependen de `Puertos` (`Grafo`, `Arboles`, `Anclaje`, `Proyeccion`, `Consulta`, `Accion`) importa ni usa sus interfaces.
   - **Qué regla disparó un hecho**: `Accion` y `Sosten` lo necesitan para que una acción "se sostenga o cae como los demás" (`Accion.lean`), pero `Hecho` no tiene campo para la regla ni para apoyos.
   - **Uso de `Hallazgos`**: `Hallazgos` necesita quién produzca `Encontrado E` y quien pase `Politica E`, y los demás módulos nunca producen ni consumen `Hallazgo` / `Informe`.
   - **Estructura de un documento con partes dentro del grafo**: lo necesitan `Arboles` y `Proyeccion` y ningún módulo lo entrega.

4. **Dependencias en sentido contrario al orden del kernel (`Puertos; Grafo; Consulta y Árboles; Anclaje; Proyección; Sostén; Acción`):**
   - **`Hallazgos` (`k0`, abajo de todo según `modulos.md`) importa `P8_Consulta` (y por él `Basico.lean`, el modelo de `Grafo`)**, contradiciendo además a `docs/spec/lean/README.md` que dice "Importa a: nadie".
   - **`Grafo` (`Operaciones.lean`/`Basico.lean`) absorbe lógica de módulos superiores**: `notarCambio` inspecciona `Ancla.huella` (**Anclaje**) y `actuar` resuelve `creador` de regla no retirada y emite `.propuesto` (**Acción**). Por eso `Sosten.lean` lee `Grafo.movido` sin importar `Anclaje`.
   - **`Arboles` no depende de `Grafo` ni `Puertos`**, aunque `modulos.md` pone a `Árboles` encima de ambos.
   - **`Sosten` no importa `Anclaje`** (usa lo que `Grafo` absorbió) y **`Accion` no usa operaciones de `ModuloSosten`** en `ModuloAccion.Cumple` (solo lo importa por `preguntar_no_dispara` y el ejemplo).

### (7) ¿Qué principio de `fundamentos.md` queda sin módulo que lo garantice?

- **Principio 5 ("Los tipos salen de lo que entró"):** es el gran ausente. Ni siquiera figura en la tabla de `modulos.md`, y **ninguno de los nueve `.lean` importa `P5_Tipos.lean`**. Quedan sin garantía de módulo: que entrar no exige un tipo (salvo indirectamente en `Arboles.unaParte` y la firma de `anclar`), modelos/variación/herencia/composición, ejes independientes y parecido de familia, el papel de un hecho (observación, requisito o decisión y qué cambia cuando deja de calzar), "cada cosa se dice una vez en su eje", y el **cruce de ejes** (`ModuloConsulta.Cumple` solo contrata una consulta `Q`, no ejes declarados ni cruce).
- **Principio 4 ("El sistema actúa, también sobre sí mismo")** queda con **garantía solo mínima / insuficiente** en `Accion`: las reglas no viven como nodos y relaciones en el grafo (son `String` opacos), las acciones solo proponen texto y no corrigen (`criterios.md` lo rechaza), no tienen disparadores ante perturbaciones ni caen cuando cae su regla (`Hecho` no registra qué regla lo creó), y nada garantiza que sldb pueda observarse a sí mismo.
- Además, en el **Principio 7**, queda sin módulo lo que toca a medir grados de certeza por zona con pesos, la decisión de si la duda es del hecho o del nodo, y la limpieza de nodos sin apoyo.
