# Ronda 2 del concilio: cruce, filtro 5W1H+ y propuesta de whitepaper (versión agy)

Fecha: 2026-11-27. Comparación completa de las tres taxonomías (`codex.md`, `agy.md`, `claude.md`), depuración con el criterio 5W1H+ de `metodologia.md`, propuesta de whitepaper de principios (30 proposiciones) y preguntas abiertas para JP.

---

## 1. Tabla de correspondencia entre las tres versiones

`codex.md` tiene **23** principios (3 ramas, 5 grupos: `1.1–5.5`), `agy.md` tiene **59** (6 clases, 17 subclases) y `claude.md` tiene **94** (86 en `A–O` y 8 reglas de trabajo en `Z`).

### 1.1 Correspondencia de los 59 principios de `agy.md`

| `agy` | Resumen corto | `codex` | `claude` | Nota de alcance |
|---|---|---|---|---|
| `1.1.1` | Qué representa `sldb` (no es grafo/biblioteca de Markdown) | `1.1` | `A.1.1`, `A.2.1` | Consenso total. |
| `1.1.2` | Núcleo indistinto entre superficie autorada y derivada (incl. escribir código) | `1.1`, `1.4` | `D.1.1`, `D.1.2` | `codex` y `claude` separan lectura y escritura de código. |
| `1.1.3` | La lógica del núcleo de `sldb` sigue la de `kimun` | — (en intro del anexo) | `O.1` | `codex` lo trata como regla de cruce, no como proposición numerada. |
| `1.1.4` | Significado y superficie como proyecciones separadas y ancladas | `1.1`, `1.4` (en anexo) | `D.1.5` | `codex` lo absorbe en `1.1`/`1.4`. |
| `1.2.1` | Las cosas significan por sus relaciones tipadas | `1.3`, `2.3` | `C.1.1`, `C.1.2` | Consenso total. |
| `1.2.2` | Fuentes entran como árboles a cualquier escala | `1.1` | `D.1.1` | En los otros dos se funde con superficie común. |
| `1.2.3` | Nodos contienen nodos; propiedades y enlaces de texto son relaciones | `1.3` | `C.1.2`, `C.1.3`, `C.1.4`, `C.1.5` | `claude` lo parte en 4; `agy` y `codex` lo funden en 1. |
| `1.2.4` | Clases, tipos, contextos y tags como marcas multieje | `1.2`, `1.3` (anexo `K-115`, `K-127`) | `D.2.6`, `C.2.1` | `claude` lo expresa como varias clases por eje (`D.2.6`). |
| `1.2.5` | Objetos actuales de `sldb` se absorben en nodos y relaciones | `1.3` (anexo `C-143`) | `D.2.3` | `codex` lo deja como nota de cobertura de `1.3`. |
| `1.3.1` | Todo hecho y relación vale en un contexto; sin universales | `2.3` | `C.1.7`, `C.2.1` | Consenso en los tres. |
| `1.3.2` | Signo ≠ símbolo; igualar cadenas nunca identifica símbolos | `2.3` (anexo `K-013`) | `C.2.2` | En `codex` y `claude` va unido a curaduría entre contextos. |
| `1.3.3` | Símbolo nace en su fuente; cruzar contextos exige curaduría explícita | `2.3` | `C.2.2` | Consenso total. |
| `2.1.1` | La realidad vive afuera en las fuentes; `sldb` no exige cambiar archivos | `3.1`, `1.2` (anexo `K-119`, `K-130`) | `A.1.3`, `B.1.1` | Consenso fuerte; `agy` además marca tensión con «tres caras equivalentes». |
| `2.1.2` | Cada pieza conserva su autoridad; manda declaración sobre índice | `3.1`, `3.2` | `B.2.2`, `B.3.1`, `B.3.2` | Consenso total. |
| `2.1.3` | Lo reconstruible se borra y recalcula sin perder conocimiento ni procedencia | `3.2` | `B.2.1` | Consenso total. |
| `2.2.1` | No todo se sigue completo; se comparan huellas, no archivos enteros | `3.3` | `A.1.2`, `D.1.3`, `F.1` | Consenso total (la copia opcional de docs enteros está en disputa). |
| `2.2.2` | Una lectura nunca modifica el store ni reconcilia en silencio | — (candidato de agente) | `G.6` | `codex` pide confirmación de JP para generalizarlo a toda consulta. |
| `2.2.3` | Huella canónica depende de datos canónicos, no de almacenamiento | `4.1` (anexo `K-077`) | `F.6` | `codex` lo deja dentro de `4.1`. |
| `3.1.1` | Anclar es fundamentar guardando lo visto, no solo un alias | `2.4` | `E.3.1` | Consenso total (`codex 2.4` y `claude E.3.2` suman además ancla a ejecución). |
| `3.1.2` | Una huella solo detecta mutaciones; no es significado ni identidad | `4.1` | `B.4.2`, `E.1.1` | Consenso total. |
| `3.1.3` | Distinguir formato, mutación de datos y cambio de contrato | `4.1` | `F.4`, `F.6`, `D.2.4` | Consenso en `agy`/`claude`; resumido en `codex 4.1`. |
| `3.1.4` | Una fuente puede cambiar fuera de `sldb`; un solo camino revisa | `4.2` | `B.1.2`, `F.3` | Consenso total. |
| `3.1.5` | Referencias por estructura/nombre estable, nunca por línea ni posición | `2.2` (anexo `A-012`) | `E.2.4`, `E.3.3` | Consenso total. |
| `3.2.1` | Ninguna pérdida de soporte se oculta ni se descarta en silencio | `4.2`, `4.3` | `H.1` | `claude H.1` añade reconexión no automática (en disputa en `agy` y `codex`). |
| `3.2.2` | Diagnóstico separa hechos, error y alerta; ninguna alerta es silenciosa | `4.5`, `3.1` (anexo `C-178`) | `F.5`, `H.2` | Consenso total. |
| `3.2.3` | Ausencia de dato ≠ dato; ambigüedad o falta se informa, nunca se adivina/simula | `4.1` (anexo `A-001`), `5.3` (`A-006`) | `H.3`, `H.4`, `H.6` | `codex` lo deja repartido o como candidato de agente; `agy` y `claude` lo suben. |
| `3.2.4` | Contradicción en contexto se marca sin resolverse sola ni bloquear | — (candidato de agente) | `H.5` | `codex` excluye `K-068` como candidato pendiente de alcance en `sldb`. |
| `3.3.1` | Juzga consistencia y traza justificaciones; no es oráculo ni autentica | — (candidato de agente) | `B.4.1` (sin trazabilidad G) | `codex` y `claude` dejan `K-019`/`K-071` en capa G de `kimun`. |
| `3.3.2` | Ningún motor, LLM ni similitud establece verdad o relación solo | — (candidato de agente) | `B.4.1` (parcial) | `codex` deja `K-022`/`K-093` como candidatos de agente. |
| `3.3.3` | La herramienta conoce sus límites y conserva regiones opacas | `4.3` (anexo `K-045`) | `D.1.3`, `D.1.4` | En los otros dos se reparte entre no perder datos e indexación parcial. |
| `4.1.1` | Todo lo modelado se declara como datos en el store | `5.4` | `J.1`, `J.2`, `I.2`, `J.4` | Consenso total. |
| `4.1.2` | Instrucciones y declaraciones en el mismo lenguaje (homoiconicidad) | `5.4` (anexo `K-035`) | — (excluida por `J-053`) | `claude` la deja fuera como forma de `kimun`/Clojure. |
| `4.1.3` | Un estándar es declaración de datos, nunca `if` en código | `5.1` (anexo `C-050`, `C-104`) | `J.3` | Consenso total. |
| `4.2.1` | Invariantes de 1 doc en el modelo; entre docs en reglas declaradas | `4.4`, `2.5` | `I.1` | Consenso total. |
| `4.2.2` | Un único lenguaje de predicados de mundo cerrado y estratificado | — (excluida `P-070`) | `I.3` | `codex` considera Datalog/mundo cerrado elección de lenguaje, no principio. |
| `4.2.3` | Ningún hecho derivado se persiste: siempre se recalcula | `3.2` (anexo `C-207`, `P-068`) | `B.2.1`, `E.3.4`, `I.3` | Consenso total. |
| `4.3.1` | Lo que no calza se resuelve por especialización, no forzando estructura | — (excluida `P-069`) | — (en disputa `D.2.1`) | Solo `agy` lo propone como principio de evolución de modelos. |
| `4.3.2` | Una clase cambiada es otra clase; instancias siguen bajo contrato original | — (en contradicción 2) | `D.2.4` | `codex` lo deja en contradicción con `CAP-065` (promover borrador). |
| `4.3.3` | No duplicar a mano lo derivable; autoaplicación como prueba viva | `5.5` | `J.5`, `K.3` | Consenso total. |
| `5.1.1` | Operaciones ortogonales (CRUD nodos/aristas, store, navegación única) | `2.6` | `L.3` | Consenso total (`codex` señala el choque con borrado de aristas derivadas). |
| `5.1.2` | Dos espacios de direcciones (estructural/semántico) independientes del disco | `2.1` | `E.2.1`, `E.2.2`, `E.2.3` | Consenso total. |
| `5.1.3` | Una arista puede terminar en documento, sección o valor | `2.2` | `C.1.6` | Consenso total. |
| `5.1.4` | Aristas derivadas son de solo lectura y se excluyen por defecto en análisis | `3.2` (solo `C-150`); excluye `C-095` | `B.2.4` (excluye `C-095`) | `codex` y `claude` excluyen `C-095` como default de consulta. |
| `5.2.1` | Nunca se pierden datos salvo pedido explícito y todo queda explícito | `4.3` | `G.1` | Consenso total. |
| `5.2.2` | Borrar con dependientes no borra en cascada: marca sin soporte | `4.3` | `G.2` | Consenso total. |
| `5.2.3` | Escritura múltiple atómica con prevalidación, sin pisar conflictos ni tragar rollback | — (mecanismo de `4.3`) | `G.3`, `G.5` | `codex` lo baja a mecanismo que realiza `4.3`. |
| `5.2.4` | Toda escritura pasa por operación completa con validación y procedencia | `5.3`, `3.1` | `G.4`, `B.3.1` | Consenso total. |
| `5.3.1` | Detección y reconciliación incremental localizada (Merkle) | `4.2` (Merkle como mecanismo) | `F.2` | `codex` sube la localización y baja Merkle a mecanismo. |
| `5.3.2` | Automatización por etapas donde cada etapa funciona sin las siguientes | — (decisión de futuro) | `N.1` | `codex` la deja fuera como decisión de calendario/arquitectura. |
| `6.1.1` | Lo genérico de una DB va en `sldb`; el dominio va afuera como plugins | `5.1` | `K.1` | Consenso total. |
| `6.1.2` | Ningún paquete del producto nombra rutas ni contenido de su propio repo | `5.1` (anexo `C-006`) | `K.3` | Consenso total. |
| `6.1.3` | Lo suelto entra a mecanismos declarados; mecanismos de plugins pueden promoverse | `5.4`, `5.1` (anexo `J-062`) | `J.4`, `K.2` | Consenso total. |
| `6.2.1` | Anillos concéntricos solo hacia adentro y unidades que absorben cambios | `5.2` (excluye `C-037`/`P-056`) | `L.4`, `Z.4` | `codex` separa orden de dependencia (`5.2`) de extracción de paquetes. |
| `6.2.2` | Única puerta pública por unidad; nadie raspa archivos ni grafo internos | `5.3` (anexo `C-051`, `P-079`) | `L.1` | Consenso total. |
| `6.2.3` | Caras externas sin lógica ni validación propia sobre una tabla única | `5.3` | `L.2`, `K.4` | Consenso total. |
| `6.2.4` | Persistencia y motor de grafo detrás de puertas intercambiables | — (decisión/contradicción) | `M.1` | `codex` la deja fuera como decisión de arquitectura/persistencia abierta. |
| `6.2.5` | El núcleo no consulta estado global oculto | `5.2` (anexo `C-025`) | `L.4` (anexo `C-025`) | Consenso en los tres (en `codex` y `claude` integrado en anillos). |
| `6.3.1` | Cada store opera de forma autónoma aunque falten links o modelos externos | — (excluye `A-007`, `A-023`) | `D.2.5`, `H.6` | `codex` considera `A-007`/`A-023` políticas operativas de vista/CI. |
| `6.3.2` | Modelo definido en su store dueño y heredado por enlaces directos | — (en contradicción 7) | `D.2.5`, `C.2.1` | En `agy` y `codex` la calificación por dueño frente a nodo global es contradicción. |

### 1.2 Principios que tiene una sola versión (o las otras dos y no `agy`)

- **Solo en `claude.md`**: `Z.1–Z.8` (8 reglas de trabajo del repo: puertas, código limpio, borrar legado, ADR probado, tierra firme, crítica ciega; `agy` y `codex` las excluyen por no pasar la prueba 1), `A.1.4` (texto y grafo en un producto), `B.2.3` (canónico ≠ guardado), `C.2.3` (lo mismo en dos fuentes son dos cosas), `D.1.4` (preservación byte a byte y offsets exactos), `E.1.2` (cuatro funciones separadas: id, contenido, hash, embedding), `M.4` (el pasado se pregunta a git).
- **Solo como proposición propia en `codex.md`**: `2.5` (preguntar qué dice un documento y qué se desprende de sus relaciones en el corpus; `agy` lo reparte entre `4.2.1` y `1.2.1`, `claude` excluye `C-091`).
- **Solo como proposición propia en `agy.md`**: `3.3.1` en su alcance de trazabilidad de justificación (`K-019`, `K-071`), `3.3.2` (ningún LLM/semejanza establece relación solo), `4.1.2` (homoiconicidad explícita), `4.3.1` (especialización en vez de forzar estructura), `5.1.4` (exclusión por defecto de aristas derivadas en análisis) y `6.3.1` (autonomía del store ante links ausentes).
- **En `codex` y `claude`, ausentes del cuerpo de `agy` porque `agy` los dejó en Contradicciones**:
  - Modelo opcional / como consecuencia (`codex 1.2`, `claude A.1.3 / D.2.1 / D.2.2` → `agy` Contradicción 2).
  - Trabajar en ambos sentidos / reversibilidad (`codex 1.4`, `claude D.1.4` → `agy` Contradicción 3).
  - Anclar resultado ejecutado (`codex 2.4`, `claude E.3.2` → `agy` Contradicción 9).
  - Guardar documentos enteros por nodos (`codex 3.3`, `claude M.2` → `agy` Contradicción 8).
  - Motor dueño de todo el grafo (`claude M.3` → `agy` Contradicción 10; `codex` lo deja en arquitectura/contradicciones).

### 1.3 Dónde dos versiones dicen cosas incompatibles

1. **Modelo obligatorio frente a documento sin modelo**: `codex 1.2` y `claude A.1.3 / D.2.1 / D.2.2` fijan en el cuerpo que una fuente no necesita modelo y el modelo es consecuencia; `agy` no lo ubica (Contradicción 2) porque choca con `K-025`/`K-085` («no hay documentos sin clase») y los contratos vigentes.
2. **Reversibilidad obligatoria**: `codex 1.4` exige ida y vuelta hacia la superficie de origen (incluido código) y `claude D.1.4` exige preservación byte a byte sobre offsets exactos; `agy` lo deja en Contradicción 3 por el choque con `K-028`/`K-046`/`K-088`/`C-152`.
3. **Reconexión de anclas**: `claude H.1` fija que la reconexión no es automática («el sensor propone y alguien declara»), tomando el lado de `kimun`; `codex` (Contradicción 4) y `agy` (Contradicción 5) lo dejan sin cerrar frente a `C-158`.
4. **Secciones no declaradas por el modelo**: `claude D.1.3` fija que lo no elegido queda en el archivo sin ser error; `codex` (Contradicción 3) y `agy` (Contradicción 4) lo dejan sin cerrar frente a `C-162`/`P-086` (ruido estructural = error).
5. **Pasado en git**: `claude M.4` eleva «el pasado se le pregunta a git» a principio; `codex` (Contradicción 8) y `agy` (Contradicción 12) lo excluyen como decisión dependiente de implementación y en tensión con `K-033`/`K-133`/`C-102`.
6. **Aristas derivadas frente a CRUD sobre toda arista**: `agy` (`5.1.1` y `5.1.4`) y `claude` (`L.3` y `B.2.4`) incluyen a la vez CRUD sobre toda arista y que las aristas estructurales no se borran sino cambiando la fuente; `codex` detecta el choque y lo deja explícitamente abierto al final de sus contradicciones.
7. **Alcance de la capa G de `kimun` en `sldb`**: `agy` (`3.2.4`, `3.3.1`, `3.3.2`) y parcialmente `claude` (`B.4.1`, `H.5`) incorporan trazabilidad, contradicciones lógicas y no-verdad de motores; `codex` los deja fuera como candidatos de agente sin confirmar para `sldb`.
8. **Motor externo dueño del grafo**: `claude M.3` lo fija como principio; `codex` lo descarta como decisión de arquitectura y contradicción con «grafo como proyección»; `agy` separa la puerta intercambiable (`6.2.4`) de la disputa sobre quién es dueño del grafo (Contradicción 10).
9. **Reglas de trabajo (`Z`)**: `claude` las conserva dentro de la taxonomía; `agy` y `codex` las expulsan por fallar la prueba 1.

---

## 2. Filtro 5W1H+ sobre los 59 principios de `agy.md`

Regla de `metodologia.md`: el whitepaper se queda con **`what`**, **`why`** y los **`how_not`** que rechazan un caso real. Todo lo que contesta solo **`how`**, **`where`** o **`when`** sale del whitepaper y **va al spec**, colgado del principio `what`/`why` que lo justifica.

### 2.1 Clasificación de los 59 principios

| `agy` | Etiqueta 5W1H+ | Destino | Prop. del whitepaper |
|---|---|---|---|
| `1.1.1` | `what` + `how_not` | Whitepaper | `1` |
| `1.1.2` | `what` | Whitepaper | `1.1` |
| `1.1.3` | `why` | Whitepaper | `1.3` |
| `1.1.4` | `what` | Whitepaper | `1.2` |
| `1.2.1` | `what` + `why` | Whitepaper | `2` |
| `1.2.2` | `how` | **Va al spec** | colgado de `1.1` |
| `1.2.3` | `what` | Whitepaper | `2.1` |
| `1.2.4` | `how` | **Va al spec** | colgado de `2.1` |
| `1.2.5` | `how` | **Va al spec** | colgado de `1.3` y `2.1` |
| `1.3.1` | `what` + `why` | Whitepaper | `2.2` |
| `1.3.2` | `how_not` | Whitepaper | `2.3` |
| `1.3.3` | `what` + `how_not` | Whitepaper (fundido) | `2.3` |
| `2.1.1` | `why` + `what` | Whitepaper | `3` |
| `2.1.2` | `what` + `how_not` | Whitepaper | `3.1` |
| `2.1.3` | `how_not` + `what` | Whitepaper | `3.2` |
| `2.2.1` | `why` + `what` | Whitepaper | `3.3` |
| `2.2.2` | `how_not` | Whitepaper | `5.2` |
| `2.2.3` | `how` | **Va al spec** | colgado de `4.1` |
| `3.1.1` | `what` + `why` | Whitepaper | `4` |
| `3.1.2` | `what` + `how_not` | Whitepaper | `4.1` |
| `3.1.3` | `how` | **Va al spec** | colgado de `4.1` |
| `3.1.4` | `why` + `what` | Whitepaper | `4.2` |
| `3.1.5` | `how_not` | Whitepaper | `2.4` |
| `3.2.1` | `how_not` | Whitepaper | `4.3` |
| `3.2.2` | `what` + `how_not` | Whitepaper | `4.4` |
| `3.2.3` | `how_not` | Whitepaper | `4.5` |
| `3.2.4` | `how_not` | Whitepaper (fundido) | `4.5` |
| `3.3.1` | `what` + `how_not` | Whitepaper | `3.4` |
| `3.3.2` | `how_not` | Whitepaper | `3.5` |
| `3.3.3` | `how` | **Va al spec** | colgado de `3` y `5` |
| `4.1.1` | `what` + `how_not` | Whitepaper | `6` |
| `4.1.2` | `how` | **Va al spec** | colgado de `6` y `1.3` |
| `4.1.3` | `how_not` | Whitepaper | `6.1` |
| `4.2.1` | `where` | **Va al spec** | colgado de `6` |
| `4.2.2` | `how` | **Va al spec** | colgado de `6` y `1.3` |
| `4.2.3` | `how_not` | Whitepaper (fundido) | `3.2` |
| `4.3.1` | `how` | **Va al spec** | colgado de `3` |
| `4.3.2` | `when` | **Va al spec** | colgado de `3.1` y `4.1` |
| `4.3.3` | `how_not` + `why` | Whitepaper | `7.1` |
| `5.1.1` | `how` | **Va al spec** | colgado de `2.1` y `7.2` |
| `5.1.2` | `what` + `how_not` | Whitepaper (fundido) | `2.4` |
| `5.1.3` | `where` | **Va al spec** | colgado de `2.1` |
| `5.1.4` | `how` | **Va al spec** | colgado de `3.1` |
| `5.2.1` | `how_not` + `why` | Whitepaper | `5` |
| `5.2.2` | `how_not` | Whitepaper | `5.1` |
| `5.2.3` | `how` | **Va al spec** | colgado de `5` |
| `5.2.4` | `how_not` + `where` | Whitepaper (fundido) | `7.2` |
| `5.3.1` | `how` | **Va al spec** | colgado de `4.2` |
| `5.3.2` | `how` + `when` | **Va al spec** | colgado de `4.2` |
| `6.1.1` | `what` + `where` | Whitepaper | `7` |
| `6.1.2` | `how_not` | Whitepaper (fundido) | `7.1` |
| `6.1.3` | `how_not` + `how` | Whitepaper (`6.2`) / **spec** (promoción de plugins) | `6.2` y spec de plugins |
| `6.2.1` | `how` + `where` | **Va al spec** | colgado de `7` |
| `6.2.2` | `where` + `how_not` | **Va al spec** | colgado de `7.2` |
| `6.2.3` | `how_not` + `what` | Whitepaper | `7.2` |
| `6.2.4` | `how` + `where` | **Va al spec** | colgado de `1` y `7` |
| `6.2.5` | `how_not` + `where` | **Va al spec** | colgado de `7` |
| `6.3.1` | `how` + `when` | **Va al spec** | colgado de `4.5` |
| `6.3.2` | `where` + `how` | **Va al spec** | colgado de `2.2` y `3.1` |

### 2.2 Lista «va al spec» (los `how`, `where` y `when` que salen del whitepaper)

Cada punto baja al spec de objetos, operaciones o mecanismos, colgado del principio del whitepaper que lo justifica:

- **Colgados de `1` / `1.1` (fuentes estructuradas, sin distinguir autoradas de derivadas)**:
  - `1.2.2` (`how`): descomponer toda fuente en árbol a cualquier escala → *spec de objetos (fuente/árbol)*.
  - `6.2.4` (`how` + `where`): puertas intercambiables de persistencia y motor de grafo (archivos, Postgres, `kimun`) → *spec de mecanismos (persistencia y grafo)*.
- **Colgados de `1.3` / `2.1` (sustrato de nodos y relaciones, lógica de `kimun`)**:
  - `1.2.4` (`how`): marcas multieje (clases, tags, contextos, namespaces) sobre nodos → *spec de objetos (tag, clase)*.
  - `1.2.5` (`how`): absorción de las 17 páginas de objeto en nodos, contenido y relaciones → *spec de objetos*.
  - `5.1.3` (`where`): aristas terminando en documento, sección o valor → *spec de objetos (arista y dirección)*.
  - `5.1.1` (`how`): cuatro ejes ortogonales de operaciones (CRUD de nodos/aristas, store entero, navegación única) → *spec de operaciones*.
- **Colgados de `2.2` / `3.1` (contexto y autoridad por origen)**:
  - `6.3.2` (`where` + `how`): modelo definido una vez en su store dueño y heredado por enlaces directos sin transitividad → *spec de mecanismos (federación)*.
  - `5.1.4` (`how`): aristas derivadas como proyecciones de solo lectura, excluidas por defecto en análisis → *spec de operaciones (consultas de grafo)*.
  - `4.3.2` (`when`): una clase cambiada es otra clase y sus instancias siguen bajo el contrato original hasta reclasificarse → *spec de objetos (ciclo de vida de modelos)*.
- **Colgados de `3` / `5` (respeto a las fuentes y no perder datos)**:
  - `3.3.3` (`how`): conservación literal de regiones opacas no operables → *spec de mecanismos (render y segmentos)*.
  - `4.3.1` (`how`): especialización de tipos en lugar de forzar estructuras → *spec de objetos (modelos)*.
  - `5.2.3` (`how`): prevalidación, transacciones atómicas, detección de conflictos y rollback explícito → *spec de mecanismos (transacciones)*.
- **Colgados de `4.1` / `4.2` / `4.5` (huellas, verificación y transparencia)**:
  - `2.2.3` (`how`): cálculo de huellas sobre forma canónica independiente del almacenamiento o sello → *spec de mecanismos (hashing)*.
  - `3.1.3` (`how`): clasificación de cambios en formato, datos y contrato → *spec de mecanismos (diagnóstico)*.
  - `5.3.1` (`how`): reconciliación incremental con árbol de Merkle y conjuntos sucios → *spec de mecanismos (Merkle y caché)*.
  - `5.3.2` (`how` + `when`): automatización por etapas (hooks, alertas, daemon opcional, evaluadores, agentes) → *spec de mecanismos (automatización)*.
  - `6.3.1` (`how` + `when`): autonomía de cada store cuando falta un store enlazado o un modelo externo → *spec de mecanismos (federación y tolerancia a fallos)*.
- **Colgados de `6` (declarar en datos)**:
  - `4.1.2` (`how`): homoiconicidad (declaraciones e instrucciones en el mismo lenguaje) → *spec de arquitectura / cruce con `kimun`*.
  - `4.2.1` (`where`): invariantes de un documento en el modelo; entre documentos en reglas declaradas → *spec de mecanismos (validación y reglas)*.
  - `4.2.2` (`how`): lenguaje único de predicados (Datalog estratificado, mundo cerrado por store) → *spec de mecanismos (lenguaje de predicados)*.
- **Colgados de `7` / `7.2` (fronteras, producto genérico y una puerta)**:
  - `6.2.1` (`how` + `where`): reparto en anillos concéntricos y unidades que absorben sus cambios → *spec de mecanismos (anillos)*.
  - `6.2.2` (`where` + `how_not`): puerta pública única por unidad; no raspar índices ni grafo internos → *spec de superficie pública*.
  - `6.2.5` (`how_not` + `where`): el núcleo no consulta estado global oculto → *spec de mecanismos (anillos)*.
  - Parte de `6.1.3` (`how`): vía para promover mecanismos genéricos nacidos en plugins hacia `sldb` → *spec de plugins*.

---

## 3. Propuesta de whitepaper: principios fundantes de sldb

**30 proposiciones** (7 de primer nivel, 23 de segundo nivel). Cada número decimal comenta al anterior. Todo lo que solo dice un contrato o un agente sin confirmación de JP queda marcado **`candidato`**.

### 1. Qué es sldb

**1.** `sldb` representa cualquier fuente con estructura derivable de forma determinista —texto, código o interfaces— como partes direccionables, consultables y ancladas a su origen; no es una biblioteca ni un grafo de Markdown.
- *Origen*: `JP textual` (`J-072`, `J-066`) y `contrato` (`C-001`). · *Fichas*: `J-072`, `J-066`, `C-001`, `P-001`, `P-002`, `P-003`, `K-007`, `K-063`, `K-142`, `CAP-001`, `CAP-056`, `CAP-061`, `CAP-062`.
- *Caso real que decide*: rechaza definir `sldb` como «grafo de documentos Markdown» o excluir símbolos de código e interfaces del núcleo.

**1.1.** El núcleo no distingue entre superficies escritas por humanos (autoradas) y superficies extraídas por máquinas (derivadas): ambas entran como árboles al mismo camino y pueden leerse y escribirse bajo la misma lógica.
- *Origen*: `JP textual` (`J-066`) y `contrato` (`C-002`). · *Fichas*: `J-066`, `C-002`, `C-125`, `P-004`, `P-072`, `CAP-002`, `CAP-056`, `CAP-061`.
- *Caso real que decide*: rechaza que `core/ir` se construya solo desde Markdown mientras el código entra como lista plana de hechos o no admite escritura.

**1.2.** Significado y superficie son dos proyecciones separadas y ancladas de una misma estructura, para que lo representado sea operable y no prosa opaca ni un conversor de formato. **`candidato`**
- *Origen*: `contrato` (`C-027`). · *Fichas*: `C-027`, `P-011`, `P-055`, `A-031`, `K-053`, `CAP-002`.
- *Caso real que decide*: rechaza acoplar las consultas de significado al formato textual de una superficie concreta o reducir `sldb` a un conversor Markdown ↔ objetos.

**1.3.** La lógica del núcleo de `sldb` sigue la lógica del núcleo de `kimun` —no el estado actual de su código—, porque todo el ecosistema posterior está pensado para envolverlo.
- *Origen*: `JP textual` (`J-047`). · *Fichas*: `J-047`, `C-134`, `C-144`, `P-070`, `P-071`, `K-136`, `K-140`, `K-141`.
- *Caso real que decide*: rechaza introducir primitivas en el spec de `sldb` que contradigan la lógica del núcleo de `kimun` o que exijan traducir reglas y recibos al envolverlo.

---

### 2. Nodos, relaciones y contexto

**2.** Las cosas no significan solas: la unidad del núcleo es el nodo direccionable y su valor proviene de las relaciones tipadas que se declaran sobre él.
- *Origen*: `JP textual` (`K-118`). · *Fichas*: `K-118`, `K-003`, `K-054`, `K-102`, `C-135`, `J-048`.
- *Caso real que decide*: rechaza tratar documentos o fichas como registros aislados donde los vínculos son texto suelto sin tipo.

**2.1.** Un nodo puede contener otros nodos y propiedades, y tanto sus propiedades como los enlaces del texto y las propias relaciones se tratan como relaciones de primera clase dentro del grafo.
- *Origen*: `JP textual` (`J-048`, `J-052`, `K-120`). · *Fichas*: `J-048`, `J-051`, `J-052`, `K-059`, `K-120`, `C-135`, `C-136`, `C-140`, `C-141`, `C-142`, `CAP-009`, `CAP-038`, `CAP-040`.
- *Caso real que decide*: rechaza dejar los enlaces `[[...]]` del texto en un índice separado de las demás aristas o impedir declarar relaciones sobre partes anidadas dentro de un nodo.

**2.2.** No existen hechos ni símbolos universales: toda proposición, relación y nombre vale dentro de un contexto que fija su sentido y sus reglas.
- *Origen*: `paráfrasis` (`K-066` «el principio 1 de todo» del dueño). · *Fichas*: `K-002`, `K-004`, `K-066`, `K-067`, `K-146`, `C-069`, `C-121`.
- *Caso real que decide*: rechaza colapsar un mismo nombre usado en dos stores o dominios distintos en un único símbolo global sin relación declarada.

**2.3.** El signo perceptible no es el símbolo: igualar cadenas de texto nunca identifica ni fusiona símbolos; extender un símbolo o cruzar contextos exige curaduría explícita.
- *Origen*: `paráfrasis` (`K-066`, `K-106`, `C-151`). · *Fichas*: `K-005`, `K-006`, `K-013`, `K-014`, `K-015`, `K-066`, `K-106`, `K-107`, `C-151`, `CAP-046`.
- *Caso real que decide*: rechaza declarar equivalentes dos conceptos o etiquetas solo porque tienen el mismo texto.

**2.4.** Toda parte se nombra dentro del espacio de nombres del store —en plano estructural o semántico— con independencia de su ubicación en disco, y nunca por una posición o número de línea frágil.
- *Origen*: `JP textual` (`J-057`) y `paráfrasis` (`J-005`, `P-026`). · *Fichas*: `J-004`, `J-005`, `J-057`, `P-023`, `P-026`, `C-118`, `C-120`, `C-167`, `A-012`, `A-029`, `A-033`, `CAP-058`.
- *Caso real que decide*: rechaza direcciones como `tasks.0.title` por posición de lista, referencias a código por línea o referencias entre stores que se rompen al mover un archivo.

---

### 3. Fuentes, autoridad y límites de verdad

**3.** La realidad vive en las fuentes externas —documentos y código del proyecto—, no dentro de `sldb`, que observa, sintetiza y genera sin exigirles que dejen de ser archivos comunes.
- *Origen*: `JP textual` (`K-119`, `K-123`, `K-130`, `K-139`). · *Fichas*: `K-119`, `K-123`, `K-130`, `K-139`, `K-147`, `A-027`, `P-020`, `C-078`.
- *Caso real que decide*: rechaza diseños que obligan a reescribir el código o los documentos normales de un proyecto para que `sldb` pueda observarlos.

**3.1.** Cada pieza conserva la autoridad que corresponde a su origen: las declaraciones mandan sobre los índices y ningún producto derivado adquiere autoridad propia.
- *Origen*: `paráfrasis` (`C-146`, `K-029`, `K-030`, `C-173`). · *Fichas*: `K-029`, `K-030`, `K-032`, `K-043`, `K-044`, `K-083`, `C-146`, `C-171`, `C-173`, `C-175`, `C-191`, `P-036`, `P-088`, `CAP-016`, `CAP-032`.
- *Caso real que decide*: rechaza que un índice reconstruible contradiga a `.sldb/store.yaml` o que editar a mano una ficha derivada reemplace a la fuente que la generó.

**3.2.** Todo lo reconstruible puede descartarse y recalcularse desde fuentes y contratos sin perder conocimiento propio ni procedencia, y ningún hecho derivado (resultados de reglas, vistas o estado de anclas) se persiste como verdad.
- *Origen*: `paráfrasis` (`K-080`, `A-015`, `A-016`, `C-181`). · *Fichas*: `K-032`, `K-043`, `K-080`, `K-084`, `K-096`, `A-015`, `A-016`, `C-068`, `C-080`, `C-165`, `C-181`, `C-182`, `C-195`, `C-207`, `P-068`, `CAP-021`, `CAP-048`, `CAP-059`.
- *Caso real que decide*: rechaza guardar padres y equivalencias de tags autorados solo en `.sldb_cache/` (donde se pierden al borrar la caché) o escribir `anchor_state` en los shards.

**3.3.** No todo documento necesita seguirse por completo: por defecto `sldb` sigue solo lo marcado y compara huellas en lugar de copiar o comparar archivos enteros.
- *Origen*: `JP textual` (`J-070`, `K-120`, `K-128`). · *Fichas*: `J-070`, `K-027`, `K-031`, `K-080`, `K-081`, `K-087`, `K-120`, `K-128`, `C-127`, `P-014`, `CAP-010`.
- *Caso real que decide*: rechaza exigir ingerir o copiar un archivo completo para vigilar una función o un campo puntual.

**3.4.** El store juzga consistencia entre hechos declarados y permite trazar cada respuesta hasta su justificación, pero no es oráculo de verdad ni autentica actores.
- *Origen*: `paráfrasis` (`P-067` D7 del dueño; `K-071` P7). · *Fichas*: `P-067`, `K-019`, `K-071`, `C-184`, `CAP-037`, `CAP-043`, `CAP-048`.
- *Caso real que decide*: rechaza construir un sistema de autenticación propio dentro de `sldb` o emitir fallos de reglas sin traza explicable.

**3.5.** Ningún motor, modelo de lenguaje ni métrica de semejanza o coocurrencia establece una verdad o una relación por sí solo: proponen y archivan, nunca promueven hechos en silencio. **`candidato`** *(paráfrasis en `kimun`; confirmar alcance en `sldb`)*
- *Origen*: `paráfrasis` (`K-070`, `K-074`, `K-145`). · *Fichas*: `K-022`, `K-070`, `K-074`, `K-093`, `K-145`, `CAP-054`, `CAP-055`.
- *Caso real que decide*: rechaza que el emparejamiento difuso (`CAP-055`) o un LLM escriba relaciones en el store como hechos verificados sin confirmación explícita.

---

### 4. Anclaje, mutaciones y transparencia

**4.** Anclar es fundamentar un hecho detectado en su realidad externa guardando una huella verificable de lo que se vio, no simplemente apuntar a un destino con un alias.
- *Origen*: `JP textual` (`K-139`, `K-058`, `K-105`) y `contrato` (`C-154`). · *Fichas*: `K-139`, `K-058`, `K-105`, `K-010`, `K-069`, `C-029`, `C-147`, `C-154`, `C-155`, `CAP-042`, `CAP-058`, `CAP-059`.
- *Caso real que decide*: rechaza tratar un alias léxico que solo resuelve el nombre (como el antiguo `AnchorDoc` de `pron`) como un ancla verificable.

**4.1.** Una huella sirve solo para detectar mutaciones y verificar vigencia: no tiene significado propio, no demuestra equivalencia y no constituye la identidad de un nodo.
- *Origen*: `paráfrasis` (`K-036`, `K-050`, `K-100`, `K-103`). · *Fichas*: `K-016`, `K-036`, `K-050`, `K-060`, `K-099`, `K-100`, `K-103`, `C-141`, `P-089`, `CAP-010`, `CAP-057`.
- *Caso real que decide*: rechaza usar `id = hash(contenido)` como identidad de un nodo o inferir de un hash consistente que el modelo leyó toda la semántica.

**4.2.** Una fuente puede cambiar sin pasar por `sldb`, por lo que toda verificación sigue un único camino que detecta la mutación y revisa solo lo dependiente de lo cambiado.
- *Origen*: `paráfrasis` (`C-126`, `K-012`, `K-049`). · *Fichas*: `C-126`, `C-065`, `K-012`, `K-049`, `K-130`, `CAP-011`, `CAP-017`, `CAP-042`.
- *Caso real que decide*: rechaza prohibir ediciones externas en disco o exigir recalcular todo el store cuando cambia una sola rama.

**4.3.** Ninguna pérdida de soporte o anclaje roto se oculta ni se descarta en silencio: cuando la fuente muta o desaparece, la rotura se declara explícitamente.
- *Origen*: `JP textual` (`J-055`, `K-105`). · *Fichas*: `J-055`, `K-105`, `K-011`, `K-092`, `K-101`, `CAP-017`, `CAP-041`, `CAP-058`, `CAP-059`.
- *Caso real que decide*: rechaza limpiar en silencio anclas huérfanas o ignorar referencias rotas en `stores check` y `anchors check`.

**4.4.** El diagnóstico produce hechos objetivos y distingue error (algo roto o que viola un contrato) de alerta (la fuente se movió respecto de lo registrado), sin que ninguna alerta sea jamás silenciosa.
- *Origen*: `paráfrasis` (`C-157`, `C-159`, `C-160` dueño 2026-10-19). · *Fichas*: `C-157`, `C-159`, `C-160`, `C-178`, `C-179`, `P-087`, `CAP-014`.
- *Caso real que decide*: rechaza hacer fallar el comando con error duro por una mutación legítima de fuente (`changed`) o esconder alertas cuando el código de salida es 0.

**4.5.** Ausencia de dato no es dato: lo no calculable, lo ambiguo, lo contradicho en un mismo contexto o lo aún inexistente se informa explícitamente, nunca se adivina, se simula ni se resuelve en silencio. **`candidato`**
- *Origen*: `agente` (`A-001`, `A-006`, `A-012`, `A-018`, `P-024`) y `paráfrasis` (`K-068`). · *Fichas*: `A-001`, `A-006`, `A-007`, `A-012`, `A-018`, `C-039`, `P-024`, `P-088`, `K-023`, `K-068`, `K-095`, `CAP-012`, `CAP-035`, `CAP-037`, `CAP-067`, `CAP-070`.
- *Caso real que decide*: rechaza que un mapa de hashes vacío informe «nada cambió», que un predicado mal escrito devuelva lista vacía, que un selector ambiguo elija el primero o que una vista muestre un mock «coming soon».

---

### 5. Integridad y cuidado de los datos

**5.** Nunca se pierden datos salvo pedido explícito, y toda consecuencia de una operación queda explicitada.
- *Origen*: `JP textual` (`J-055`, `K-124`). · *Fichas*: `J-055`, `P-061`, `K-124`, `CAP-026`.
- *Caso real que decide*: rechaza reescrituras con pérdida silenciosa de contenido o retirar mecanismos (como el journal) perdiendo metadatos sin declarar dónde van (`K-164`).

**5.1.** Borrar un elemento con dependientes no borra en cascada ni se oculta: los dependientes quedan marcados como sin soporte, y borrarlos o purgarlos requiere pedido explícito o política declarada.
- *Origen*: `JP textual` (`J-055`, `K-124`). · *Fichas*: `J-055`, `P-061`, `K-124`, `K-109`.
- *Caso real que decide*: rechaza que borrar un documento o un tag elimine automáticamente las fichas, anclas o aristas que dependían de él.

**5.2.** Una lectura o consulta nunca modifica el store ni reconcilia el estado en silencio. **`candidato`** *(generalización de `C-163` a toda lectura)*
- *Origen*: `paráfrasis` (`C-163` dueño para `anchors check`) y `contrato` (`C-081`, `A-024`). · *Fichas*: `C-163`, `C-081`, `A-024`, `P-090`, `CAP-058`.
- *Caso real que decide*: rechaza que una consulta (`find`, `anchors check`, `read_store`) migre el layout del store o escriba reconexiones sin bandera explícita.

---

### 6. Declarar en datos

**6.** Todo lo modelado —reglas, vistas, selectores, notaciones, máquinas de estado y operaciones— se declara como datos dentro del store, nunca como tablas sueltas ni lógica privada en código del consumidor.
- *Origen*: `JP textual` (`J-016`, `J-035`, `J-078`) y `contrato` (`C-049`). · *Fichas*: `J-016`, `J-035`, `J-078`, `C-049`, `C-180`, `A-016`, `A-017`, `A-018`, `A-019`, `A-020`, `P-015`, `P-065`, `CAP-016`, `CAP-035`, `CAP-048`, `CAP-049`, `CAP-050`.
- *Caso real que decide*: rechaza mantener la taxonomía de operaciones en una tabla Markdown suelta o programar reglas de `deskops` en código Python fuera de documentos del store.

**6.1.** Un estándar o dominio (como una notación visual o un flujo) es una declaración de datos y nunca ramas condicionales dentro del motor, los resolvedores o las vistas. **`candidato`**
- *Origen*: `contrato` (`C-050`, `C-104` ADR aceptado). · *Fichas*: `C-050`, `C-104`, `A-016`, `CAP-050`, `CAP-051`.
- *Caso real que decide*: rechaza agregar `if notation == "UML"` en el resolvedor o en el renderizador de vistas.

**6.2.** Lo que vive suelto fuera de un mecanismo declarado de `sldb` entra a ese mecanismo sin convivir con él.
- *Origen*: `JP textual` (`J-054`). · *Fichas*: `J-054`, `P-062`.
- *Caso real que decide*: rechaza mantener transiciones sueltas conviviendo en paralelo una vez que exista el mecanismo de máquinas de estado.

---

### 7. Fronteras del producto y una sola puerta

**7.** Lo genérico de una base de datos vive en `sldb`; el contenido de dominio, las notaciones concretas, los flujos de trabajo y los agentes viven afuera como plugins.
- *Origen*: `JP textual` (`J-036`, `J-040`). · *Fichas*: `J-036`, `J-040`, `J-006`, `J-037`, `J-065`, `J-079`, `A-016`, `P-015`, `P-016`, `P-017`, `P-076`, `C-072`, `C-103`, `C-210`.
- *Caso real que decide*: rechaza dejar las notaciones builtin de `specIR`, los workflows de `deskops` o el agente bibliotecario dentro del paquete genérico `sldb`.

**7.1.** Ningún paquete del producto puede nombrar rutas, modelos ni contenido específico de su propio repositorio, y lo que puede derivarse de una fuente no se duplica escribiéndolo a mano. **`candidato`**
- *Origen*: `contrato` (`C-006`, `C-011`) y `JP textual` (`K-122` sobre no duplicidad). · *Fichas*: `C-006`, `C-007`, `C-008`, `C-011`, `C-012`, `C-016`, `P-005`, `P-039`, `P-040`, `P-084`, `K-122`, `CAP-061`, `CAP-062`.
- *Caso real que decide*: rechaza mantener prefijos como `desk/` o `knowledge/` incrustados en `src/sldb/cli/` o escribir a mano inventarios que `selfdoc` ya deriva.

**7.2.** Las caras hacia afuera (CLI, HTTP, MCP y editores) exponen una única tabla de operaciones completas y validadas —con su procedencia—, sin agregar lógica ni validación propia y sin saltarse reglas.
- *Origen*: `JP textual` (`J-016`) y `paráfrasis`/`contrato` (`C-108`, `C-112`, `C-124`). · *Fichas*: `J-011`, `J-016`, `J-064`, `C-024`, `C-032`, `C-055`, `C-108`, `C-109`, `C-110`, `C-111`, `C-112`, `C-114`, `C-124`, `C-171`, `C-197`, `C-198`, `P-029`, `P-031`, `P-059`, `P-065`, `P-077`, `CAP-026`, `CAP-032`, `CAP-069`, `CAP-070`.
- *Caso real que decide*: rechaza que `docs update` omita las reglas `on_write`, que una interfaz escriba Markdown directo sin pasar por `sldb` o que CLI, HTTP y MCP mantengan vocabularios distintos.

---

## 4. Preguntas reales para JP (solo lo que el whitepaper no puede cerrar sin él)

No se incluyen contradicciones ya corregidas por fecha ni elecciones de implementación que pertenecen al spec (como git vs journal, calificación de modelos en federación, Postgres local o migración de ids `sldb://`). Estas **9 preguntas** sí bloquean proposiciones del whitepaper:

1. **Identidad de una parte o documento** *(afecta a `2.4`)*: ¿Un elemento marcado necesita un id propio opaco independiente de su dirección (`K-016`, `K-108`, `C-145`), la dirección estructural *es* su identidad (`C-119`), o conviene dejar de hablar de identidad y solo monitorear archivos y marcas ancladas (`K-129`)?
2. **Fuente sin modelo frente a clase obligatoria** *(afecta a `1.1` y `1.3`)*: ¿Puede entrar y existir en `sldb` una fuente sin modelo ni clase (`J-048`, `C-125`, `C-137`), o todo documento seguido pertenece al menos a una clase como dice el núcleo de `kimun` (`K-025`, `K-085`)?
3. **Alcance de la reversibilidad exacta** *(afecta a `1.1` y `1.2`)*: ¿La ida y vuelta exacta sigue siendo obligación cuando `sldb` edita una fuente autorada (`C-001`, `C-113`), separándola de las proyecciones generadas que no prometen volver (`K-028`, `K-088`, `C-152`), o deja de ser obligación en general?
4. **Secciones que el modelo no declara** *(afecta a `3` y `4.4`)*: Cuando un archivo seguido bajo un modelo trae encabezados o bloques no declarados por el modelo, ¿son error que bloquea (`C-162`, `P-086`) o quedan en el archivo sin ser error ni entrar al grafo (`C-149`, `K-087`)?
5. **Reconexión ante un único candidato** *(afecta a `4.3`)*: Si un destino se renombra y hay una sola coincidencia clara, ¿`sldb` reconecta automáticamente avisando con alerta (`C-158`, `CAP-058`) o el sensor solo propone y un actor declara la continuidad (`C-148`, `K-111`)?
6. **Ancla a un resultado ejecutado frente a `DA1`** *(afecta a `4` y `6`)*: ¿Un valor hasheado puede venir de una ejecución disparada como hook dentro de `sldb` (`J-067`, `K-052`), o la ejecución siempre ocurre afuera y `sldb` solo ancla el documento/recibo resultante (`A-017`, `C-189`)?
7. **Verdad humana frente a verificación y alcance de capa G en `sldb`** *(afecta a `3.4`, `3.5` y `4.5`)*: ¿En `sldb` basta con consistencia bivaluada en mundo cerrado y trazabilidad de origen (`C-184`, `P-067`), o el whitepaper ya debe fijar cómo se resuelve la tensión entre «el humano tiene la autoridad máxima» (`K-097`) y «lo que dice un humano puede estar mal» (`K-145`, `K-022`) junto al eje de `D-G` (`K-162`)?
8. **Guardar contenido y propiedad del grafo** *(afecta a `3.1` y `3.3`)*: ¿Cómo conviven «el store nunca copia el ambiente y el grafo es proyección» (`K-031`, `K-081`, `C-090`) con «la persistencia también puede guardar documentos enteros por nodos y el motor es dueño de todo el grafo» (`J-071`, `J-022`, `C-129`)?
9. **Borrar una arista estructural derivada** *(afecta a `2.1` y `5.1`)*: Si toda arista admite borrar (`P-063`) pero una arista estructural deriva de la fuente (`C-150`), ¿pedir borrar esa arista se rechaza por ser derivada o se traduce en editar la fuente que la produce?
