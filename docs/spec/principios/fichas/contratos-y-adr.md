# Fichas de fuentes: contratos y decisiones de arquitectura

Paso 1 y 2 de [la metodología](../metodologia.md), grupo «contratos declarados y ADR» (órdenes de autoridad 3 y 4). Las fichas no concluyen cuáles son los principios: solo extraen afirmaciones, con su cita, su autor y su razón. Toda cita fue comprobada con búsqueda de texto contra el archivo y la línea indicada; las citas que cruzan varias líneas llevan el rango. Las marcas «duda del extractor» son del agente que hizo las fichas.

Nota de método: cuando un documento no atribuye la afirmación a JP o al dueño con fecha, «Quién lo dice» es «documento (autor sin nombre)». Un encabezado «Decision Maker: the owner» se anota como atribución del ADR entero, no de cada frase. «Fecha» es la que da el documento; si no da, la de `git log -1` (último cambio, no necesariamente creación).

## Inventario

| ruta | fecha | quién lo escribió / decide | estado declarado | orden |
|---|---|---|---|---|
| `contracts/identity.toml` | git 2026-11-25; `[status].resolved` 2026-10-03 | autor sin nombre (primera persona: «Primero los declaré producto»); «decisión del autor» | ninguno declarado (el bloque `[status]` dice «activo») | 3 |
| `contracts/layers.toml` | git 2026-11-26 | autor sin nombre (primera persona: «Mi primer mapa los omitió»); «decisión revisable del coordinador» | ninguno declarado | 3 |
| `contracts/integration.contract.yaml` | git 2026-10-19 | no se declara | ninguno declarado | 3 |
| `contracts/schemas/, contracts/fixtures/, contracts/queries/` | — | — | no leídos (ver «Lo que no leí») | 3 |
| `AGENTS.md` | git 2026-11-16 | no se declara | ninguno declarado | 3 |
| `/home/jp/proyectos/SLDB_1/AGENTS.md` | mtime 2026-11-25 (fuera de git) | no se declara; atribuye decisiones a «2026-11-25» | ninguno declarado | 3 |
| `standards.md` | git 2026-09-15 | no se declara | ninguno declarado; «mandatory» en su texto; su tabla de cumplimiento es «Historical assessment» (duda del extractor: orden 3 por ser norma del repo, pero es anterior al refactor) | 3 |
| `README.md` | git 2026-11-25; frases internas de 2026-09-13 | no se declara | banner «Active»; el cuerpo dice «frozen checkout» (duda del extractor: el README no figura en la tabla de autoridad; se trata como 5) | 5 |
| `docs/architecture/anchoring.md` | git 2026-11-06 (reglas del dueño: 2026-10-19 y 2026-10-20) | «Documento de autoridad de sldb»; secciones 3-5 atribuyen reglas al dueño | ninguno declarado | 5 |
| `docs/architecture/archived-branches.md` | 2026-10-18 | no se declara | ninguno declarado | 5 |
| `docs/architecture/bootstrap-model-set.md` | 2026-11-07 | redactor (agente); «Decisión del dueño: PENDIENTE» | «documento de diseño … recomienda; no decide» | 5 |
| `docs/architecture/code-anchoring.md` | git 2026-11-25; Estado 2026-10-20 | dueño (decisiones citadas, 2026-10-20) | «implementado» (no «Accepted») | 5 |
| `docs/architecture/code-docstring-indexing-handoff.md` | git 2026-11-21; History 2026-10-18 | agente (handoff a «next agent») | «History … kept as its working record» | 5 |
| `docs/architecture/code-docstring-indexing.spec.md` | 2026-10-18 | no se declara | «Status (2026-10-18): implemented» | 5 |
| `docs/architecture/current-cli-tree.md` | 2026-09-13 (verificado) | no se declara | ninguno declarado (verificado contra el código ese día) | 5 |
| `docs/architecture/current-source-tree.md` | 2026-09-13 (verificado) | no se declara | ninguno declarado | 5 |
| `docs/architecture/current-system-overview.md` | 2026-09-13 | no se declara | ninguno declarado | 5 |
| `docs/architecture/database_component_diagram.md` | git 2026-05-16 | no se declara | ninguno declarado | 5 |
| `docs/architecture/derived-store-boundary.md` | 2026-11-04; decisión del dueño 2026-10-29 | dueño (2026-10-29) | «implementado» | 5 |
| `docs/architecture/deskops-boundary-proposal.md` | git 2026-10-17 | no se declara | «Proposal» en el título | 5 |
| `docs/architecture/edges.md` | 2026-11-06 | no se declara | «contrato e implementación del nodo GO09» | 5 |
| `docs/architecture/edges-retirement-plan.md` | 2026-10-18 | «Decisión del mantenedor» | «retiro cancelado» | 5 |
| `docs/architecture/evidence-model-family.md` | 2026-11-07 | redactor (agente); decide el dueño | «documento de diseño … Compara y recomienda; no decide»; §6 «PENDIENTE» | 5 |
| `docs/architecture/graph-backend.md` | 2026-11-05 y 2026-11-06 | no se declara | «contrato del nodo GO03» / «GO04» | 5 |
| `docs/architecture/journal-authority.md` | 2026-11-04 (§4: 2026-11-26); decisión del dueño 2026-10-29 | dueño (2026-10-29) | «implementado» | 5 |
| `docs/architecture/mcp.md` | git 2026-11-18 | no se declara | ninguno declarado | 5 |
| `docs/architecture/mechanism-in-sldb-content-in-specir.md` | 2026-11-25 | Decision Maker: the owner | Accepted, not yet executed | 4 |
| `docs/architecture/model-authoring.md` | git 2026-11-06 | no se declara | ninguno declarado | 5 |
| `docs/architecture/model-federation-on-the-graph.md` | 2026-10-17 | no se declara | «propuesta … sin implementar» | 5 |
| `docs/architecture/notations-and-views.md` | git 2026-11-26 | no se declara | ninguno declarado | 5 |
| `docs/architecture/one-address-grammar-two-spaces.md` | 2026-11-25 (corregido 2026-11-26) | Decision Maker: the owner (pending); puntos 4 y 5 confirmados por el dueño 2026-11-26 | Draft | 5 |
| `docs/architecture/one-command-taxonomy-served-by-fastmcp.md` | 2026-11-25 | Decision Maker: the owner | Accepted; kept in the drawer, not started | 4 |
| `docs/architecture/project-graph.md` | git 2026-11-06 | no se declara | ninguno declarado | 5 |
| `docs/architecture/pron-is-archived.md` | 2026-11-25 | Decision Maker: the owner | Accepted, not yet executed in code | 4 |
| `docs/architecture/provenance.md` | 2026-10-20 | dueño pidió implementarlo (2026-10-20); «Pendiente del dueño: confirmar» | etapas «Hecha»; confirmación del dueño pendiente | 5 |
| `docs/architecture/refactored_components.md` | git 2026-05-16 | no se declara | ninguno declarado | 5 |
| `docs/architecture/references.md` | git 2026-11-06 | no se declara | ninguno declarado | 5 |
| `docs/architecture/rules-language.md` | 2026-11-07 | no se declara | «contrato … GO02, implementado por GO05» | 5 |
| `docs/architecture/rules.md` | 2026-11-06 | no se declara | «contrato e implementación GO06/GO08» | 5 |
| `docs/architecture/segments-and-transclusion.md` | git 2026-11-06 | no se declara | ninguno declarado | 5 |
| `docs/architecture/selectors.md` | git 2026-11-06 | no se declara | ninguno declarado | 5 |
| `docs/architecture/semantic-export-boundary.md` | git 2026-10-19; nota 2026-10-18 | no se declara | ninguno declarado | 5 |
| `docs/architecture/sldb-absorbs-kgdb.md` | 2026-09-20 (enmienda 2026-09-20) | Decision Maker: the owner | Accepted | 4 |
| `docs/architecture/sldb-text-layer-vs-kgdb-graph-layer.md` | 2026-06-19 | «Local architecture discussion in the SLDB repo» | Superseded por sldb-absorbs-kgdb (2026-09-20); el cuerpo dice «Proposed» en el ADR que lo reemplaza | 5 |
| `docs/architecture/smg-ir.md` | git 2026-09-29 | no se declara | ninguno declarado | 5 |
| `docs/architecture/store-declaration.md` | git 2026-11-20 | no se declara | ninguno declarado | 5 |
| `docs/architecture/store-extraction-proposal.md` | 2026-10-18 (traído desde graph_ui) | no se declara | «Estado: draft» | 5 |
| `docs/architecture/superseded-code-audit.md` | 2026-09-24 (línea base) | no se declara | ninguno declarado (inventario «sin refactor») | 5 |
| `docs/architecture/surface-is-an-editor-contract.md` | 2026-11-25 | Decision Maker: the owner | Accepted, not yet executed | 4 |
| `docs/architecture/tags.md` | git 2026-11-11 | no se declara | ninguno declarado | 5 |
| `docs/architecture/transactions.md` | git 2026-11-20 | no se declara | ninguno declarado | 5 |
| `docs/architecture/views.md` | git 2026-11-19 | no se declara | ninguno declarado | 5 |
| `docs/architecture/what-the-graph-is-not-being-asked.md` | 2026-09-20 («Review») | no se declara | «Review» | 5 |
| `docs/architecture/architecture.html y docs/architecture/spec2viz/` | — | — | no leídos | — |
| `docs/spec/decisiones/el-kernel-sigue-la-logica-de-kimun.md` | 2026-11-26 | JP; «las respuestas de la tabla dicen de quién es cada una» | «fijado por JP» | 4 |
| `docs/spec/mecanismos/anillos.md` | 2026-11-27 | JP: «reparto confirmado por JP el 2026-11-27 ("demosle")»; secciones «Abierto» sin cerrar | «reparto confirmado»; lo «Abierto» no (duda del extractor: orden 4 solo para el reparto) | 4 |

Conteo de documentos por estado declarado (solo los documentos leídos; ver inventario):
ADR con título «ADR:» — Accepted: 5 · Draft: 1 · Superseded: 1 · sin estado: 0. Otras páginas con estado fijado por JP (decisión del kernel y anillos): 2. Resto de `docs/architecture`: «implementado/contrato» 9, propuesta o diseño sin decidir 5, borrador 1, sin estado declarado 24.

## Fichas

### C-001

- **Afirmación**: sldb es un sistema para representar cualquier cosa con estructura derivable de forma determinista como documentos direccionables, consultables, anclados a su origen y reversibles a su superficie.
- **Cita**: «Un sistema para representar cualquier cosa con estructura derivable de forma determinista —documentos, código, interfaces de programa— como documentos direccionables, consultables, anclados a su origen y reversibles a su superficie.» — `contracts/identity.toml:11-13`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-25 (git; el contrato no fecha cada frase)
- **Tipo**: principio candidato
- **Razón dada**: «Por qué no dice «biblioteca de Markdown», que es lo que decía antes:» — `contracts/identity.toml:20`

### C-002

- **Afirmación**: Markdown es la superficie autorada, el código es la superficie derivada, el núcleo no distingue entre las dos y esa indistinción es el producto.
- **Cita**: «Markdown es la superficie autorada: la que un humano escribe. Los árboles sintácticos de código son la superficie derivada: la que una máquina extrae. El núcleo no distingue entre las dos, y esa indistinción es el producto.» — `contracts/identity.toml:15-17`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-25 (git; el contrato no fecha cada frase)
- **Tipo**: principio candidato
- **Razón dada**: «1.368 de los 1.551 documentos del almacén no vienen de Markdown.» — `contracts/identity.toml:22`

### C-003

- **Afirmación**: De los 1.551 documentos del almacén propio, 1.368 vienen de `ast.parse()` sobre Python y de introspección de argparse, no de Markdown.
- **Cita**: «1.368 de los 1.551 documentos del almacén no vienen de Markdown. Vienen de `ast.parse()` sobre Python (1.279) y de introspección de argparse (89).» — `contracts/identity.toml:22-23`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-25 (git; el contrato no fecha cada frase)
- **Tipo**: hecho de implementación
- **Razón dada**: ninguna

### C-004

- **Afirmación**: La abstracción de superficie está ejercitada por tres adaptadores derivados y nunca por una segunda superficie autorada: es una capacidad declarada y no verificada.
- **Cita**: «`MarkdownASTHandler` es la única implementación concreta de `BaseASTHandler` tras 317 commits. La abstracción está ejercitada por tres adaptadores derivados, pero nunca por una segunda superficie autorada: es una capacidad declarada y no verificada.» — `contracts/identity.toml:35-38`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-25 (git; el contrato no fecha cada frase)
- **Tipo**: hecho de implementación
- **Razón dada**: ninguna

### C-005

- **Afirmación**: La única pregunta de identidad que queda abierta es la de la superficie autorada.
- **Cita**: «Con esto, la única pregunta de identidad que queda abierta es la de la superficie autorada, que es un asunto de diseño y no una contradicción.» — `contracts/identity.toml:200-201`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-25 (git; el contrato no fecha cada frase)
- **Tipo**: pregunta abierta
- **Razón dada**: ninguna

### C-006

- **Afirmación**: Ningún paquete del producto puede nombrar nada específico de este repositorio (modelo de autoaplicación, ruta del árbol, documento del almacén propio).
- **Cita**: «Ningún paquete de acá puede nombrar nada específico de este repositorio: ni un modelo de autoaplicación, ni una ruta del árbol, ni un documento del almacén propio.» — `contracts/identity.toml:50-52`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-25 (git; el contrato no fecha cada frase)
- **Tipo**: principio candidato
- **Razón dada**: «Si lo hace, el producto deja de ser instalable por otro y pasa a describir su propia casa.» — `contracts/identity.toml:52-53`

### C-007

- **Afirmación**: La autoaplicación (el repositorio usándose a sí mismo) no es andamiaje ni demostración: es la instancia mayor que existe del producto.
- **Cita**: «No es andamiaje ni demostración: es la instancia mayor que existe del producto, y por eso vive versionada.» — `contracts/identity.toml:82-83`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-25 (git; el contrato no fecha cada frase)
- **Tipo**: decisión
- **Razón dada**: «y por eso vive versionada.» — `contracts/identity.toml:83`

### C-008

- **Afirmación**: Lo específico del repositorio es el contenido del almacén, no los modelos que lo estructuran; la frontera producto/autoaplicación pasa por ahí.
- **Cita**: «Lo específico de este repositorio es el CONTENIDO del almacén, no los modelos que lo estructuran. Esa es la frontera correcta, y la anterior confundía el contrato con su instancia.» — `contracts/identity.toml:92-94`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-25 (git; el contrato no fecha cada frase)
- **Tipo**: principio candidato
- **Razón dada**: «Confundí el modelo con su única instancia.» — `contracts/identity.toml:68`

### C-009

- **Afirmación**: Un directorio ajeno declarado es honesto; uno sin declarar vuelve indecidible la identidad del sistema.
- **Cita**: «un directorio prestado y declarado es honesto, uno sin declarar hace que la identidad del sistema sea indecidible.» — `contracts/identity.toml:125-126`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-25 (git; el contrato no fecha cada frase)
- **Tipo**: principio candidato
- **Razón dada**: ninguna

### C-010

- **Afirmación**: Una identidad que no rechaza nada no es identidad; el contrato lista cuatro rechazos y marca cuáles son mecanizables.
- **Cita**: «Una identidad que no rechaza nada no es identidad.» — `contracts/identity.toml:144`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-25 (git; el contrato no fecha cada frase)
- **Tipo**: principio candidato
- **Razón dada**: ninguna

### C-011

- **Afirmación**: La identidad rechaza la documentación escrita a mano sobre algo que `selfdoc` deriva (no mecanizado; `tools/check_claims.py` cubre parcialmente cuando miente).
- **Cita**: «documentación escrita a mano sobre algo que `selfdoc` deriva» — `contracts/identity.toml:154`
  - También: «parcialmente cubierto por tools/check_claims.py, que detecta cuando miente» — `contracts/identity.toml:156`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-25 (git; el contrato no fecha cada frase)
- **Tipo**: principio candidato
- **Razón dada**: ninguna

### C-012

- **Afirmación**: La identidad rechaza un modelo de autoaplicación importado desde un paquete del producto (mecanizado por `tools/check_identity.py` en core, runtime, store y api; en models y cli solo se cuenta la deuda).
- **Cita**: «un modelo de autoaplicación importado desde un paquete del producto» — `contracts/identity.toml:159`
  - También: «aplica a core, runtime, store y api; en models y cli la frontera corre por dentro y solo se cuenta la deuda» — `contracts/identity.toml:161`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-25 (git; el contrato no fecha cada frase)
- **Tipo**: mecanismo
- **Razón dada**: ninguna

### C-013

- **Afirmación**: La identidad rechaza un directorio de primer nivel versionado y sin clasificar en `identity.toml` (mecanizado).
- **Cita**: «un directorio de primer nivel versionado y sin clasificar en este archivo» — `contracts/identity.toml:164`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-25 (git; el contrato no fecha cada frase)
- **Tipo**: mecanismo
- **Razón dada**: ninguna

### C-014

- **Afirmación**: La identidad del repositorio era indecidible mientras se declarara congelado y recibiera subsistemas nuevos; no se podía responder «¿este cambio corresponde?».
- **Cita**: «Importa porque la identidad era indecidible mientras la contradicción siguiera en pie: no se podía responder «¿este cambio corresponde?» en un repositorio que se declaraba cerrado y recibía subsistemas nuevos.» — `contracts/identity.toml:196-198`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-10-03 (campo `resolved` del bloque `[status]`)
- **Tipo**: principio candidato
- **Razón dada**: ninguna

### C-015

- **Afirmación**: El congelamiento del 2026-09-07 no ocurrió: el repositorio está activo.
- **Cita**: «El relevo nunca ocurrió. El sucesor murió antes que el antecesor, así que esto no es un proyecto congelado con trabajo residual: es el proyecto vigente.» — `contracts/identity.toml:183-184`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-10-03
- **Tipo**: hecho de implementación
- **Razón dada**: «223 commits después de la fecha» — `contracts/identity.toml:176`

### C-016

- **Afirmación**: Mientras existan los dos cruces de frontera listados, «el producto es genérico» es aspiracional.
- **Cita**: «Mientras existan, «el producto es genérico» es aspiracional.» — `contracts/identity.toml:258-259`
  - También: «Un prefijo permitido es una política del proyecto que usa la biblioteca, no de la biblioteca.» — `contracts/identity.toml:271-272`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-25 (git; el contrato no fecha cada frase)
- **Tipo**: hecho de implementación
- **Razón dada**: ninguna

### C-017

- **Afirmación**: Seis funciones de `cli/` usadas por código de producción de deskops y spec2viz no existen como operaciones: existen envueltas en el transporte.
- **Cita**: «seis operaciones no existen como operaciones: existen envueltas en el transporte» — `contracts/identity.toml:377`
  - También: «subirlas a la capa de operaciones; el transporte las llama desde ahí» — `contracts/identity.toml:378`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-25 (git; el contrato no fecha cada frase)
- **Tipo**: hecho de implementación
- **Razón dada**: ninguna

### C-018

- **Afirmación**: Los consumidores de la superficie pública se reparan al final, por decisión del autor (sin nombrar).
- **Cita**: «Los consumidores se reparan AL FINAL, por decisión del autor.» — `contracts/identity.toml:303`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-25 (git; el contrato no fecha cada frase)
- **Tipo**: decisión
- **Razón dada**: «los pasos que solo agregan nombres públicos no rompen nada, y la ruptura se» — `contracts/identity.toml:304`

### C-019

- **Afirmación**: Un paquete puede importar de su propia capa o de una más baja, nunca hacia arriba; la capa 0 no importa nada del sistema.
- **Cita**: «Regla: un paquete puede importar de su propia capa o de cualquiera MÁS BAJA. Nunca hacia arriba. La capa 0 no importa nada del sistema, y por eso es la única que se puede extraer y usar sola.» — `contracts/layers.toml:6-8`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-26 (git; el contrato no fecha cada frase)
- **Tipo**: mecanismo
- **Razón dada**: «El orden no es una preferencia de estilo: es lo que decide si una pieza se puede probar aislada y si alguien puede entender una parte sin cargar el resto.» — `contracts/layers.toml:10-11`

### C-020

- **Afirmación**: Mientras la lista de excepciones (`[allow] upward`) tenga entradas, el orden de capas es aspiracional, no bloqueable.
- **Cita**: «tenga entradas, el orden de capas es aspiracional, no bloqueable.» — `contracts/layers.toml:77`
  - También: «Retirar una entrada de esta lista es el criterio de terminado de su reparación.» — `contracts/layers.toml:83`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-26 (git; el contrato no fecha cada frase)
- **Tipo**: hecho de implementación
- **Razón dada**: ninguna

### C-021

- **Afirmación**: La capa 0 (núcleo) convierte texto en estructura y estructura en texto, con los tipos de documento y la configuración de renderizado.
- **Cita**: «Convierte texto en estructura y estructura en texto, junto con los tipos de documento y la configuración que decide qué se permite al renderizar.» — `contracts/layers.toml:18-19`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-26 (git; el contrato no fecha cada frase)
- **Tipo**: hecho de implementación
- **Razón dada**: ninguna

### C-022

- **Afirmación**: Core, models y runtime son mutuamente dependientes; mientras lo sean, ninguno se puede extraer solo.
- **Cita**: «Declararlos juntos no disuelve el problema: lo nombra. Mientras esta capa tenga tres paquetes mutuamente dependientes, ninguno se puede extraer solo.» — `contracts/layers.toml:26-27`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-26 (git; el contrato no fecha cada frase)
- **Tipo**: hecho de implementación
- **Razón dada**: «Separarlos en capas distintas produciría tres ciclos en vez de describir el sistema.» — `contracts/layers.toml:23-24`

### C-023

- **Afirmación**: La capa de persistencia guarda, indexa y consulta; conoce los contratos y no conoce la interfaz.
- **Cita**: «Guarda, indexa y consulta. Conoce los contratos, no conoce la interfaz ni la forma en que un humano pide las cosas.» — `contracts/layers.toml:36-37`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-26 (git; el contrato no fecha cada frase)
- **Tipo**: mecanismo
- **Razón dada**: ninguna

### C-024

- **Afirmación**: La capa de operaciones (`api`) es la frontera pública para quien integra sin pasar por la línea de comandos.
- **Cita**: «Las operaciones compuestas sobre el almacén: lo que un programa querría llamar. Es la frontera pública para quien integra sin pasar por la línea de comandos.» — `contracts/layers.toml:45-46`
  - También: «No debe contener lógica que un programa necesite: si algo ahí hace falta sin la terminal, va en la capa 3.» — `contracts/layers.toml:50-51`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-26 (git; el contrato no fecha cada frase)
- **Tipo**: principio candidato
- **Razón dada**: ninguna

### C-025

- **Afirmación**: El núcleo no debe consultar estado global para decidir qué le está permitido (reparación pendiente R1).
- **Cita**: «El núcleo no debe consultar estado global para decidir qué le está permitido.» — `contracts/layers.toml:110-111`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-26 (git; el contrato no fecha cada frase)
- **Tipo**: decisión
- **Razón dada**: ninguna

### C-026

- **Afirmación**: Principio del dueño citado: las invariantes de un documento son del modelo (RuleDoc valida con pydantic; el parser vive en el almacén, de ahí la arista pendiente R6).
- **Cita**: «(principio del dueño: las invariantes de un documento son del modelo)» — `contracts/layers.toml:171-172`
- **Quién lo dice**: dueño (el texto no da fecha; bootstrap-model-set.md lo fecha 2026-11-05, ver C-206)
- **Fecha**: 2026-11-26 (git; el contrato no fecha cada frase)
- **Tipo**: principio candidato
- **Razón dada**: ninguna

### C-027

- **Afirmación**: El eje `representacion` (MeaningNode y SurfaceNode: significado y superficie como proyecciones ancladas) es la idea del sistema; sin él queda un conversor de formato.
- **Cita**: «es *la* idea del sistema; sin esto lo que queda es un conversor de formato» — `contracts/layers.toml:219`
  - También: «MeaningNode y SurfaceNode: significado y superficie como proyecciones ancladas» — `contracts/layers.toml:217`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-26 (git; el contrato no fecha cada frase)
- **Tipo**: principio candidato
- **Razón dada**: ninguna

### C-028

- **Afirmación**: El eje `render` es árbol a texto reversible; sin él la representación es un volcado, no un lugar donde trabajar.
- **Cita**: «árbol a texto reversible; sin esto la representación es un volcado, no un lugar donde trabajar» — `contracts/layers.toml:225`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-26 (git; el contrato no fecha cada frase)
- **Tipo**: principio candidato
- **Razón dada**: ninguna

### C-029

- **Afirmación**: Calcular y comparar huellas que detectan deriva es de identidad: hace verificable un documento derivado contra su origen; sin eso el sistema produce documentación, con eso proyecciones con detección de rancidez.
- **Cita**: «De identidad porque es lo que hace que un documento derivado sea verificable contra su origen. Sin esto el sistema produce documentación; con esto produce proyecciones con detección de rancidez.» — `contracts/layers.toml:487-489`
  - También: «calcular y comparar las huellas que detectan deriva» — `contracts/layers.toml:484`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-26 (git; el contrato no fecha cada frase)
- **Tipo**: principio candidato
- **Razón dada**: ninguna

### C-030

- **Afirmación**: pydantic y pyyaml son transversales por diseño: el sistema entero está hecho de modelos validados.
- **Cita**: «`pydantic` y `pyyaml` son transversales por diseño —el sistema entero está hecho de modelos validados—» — `contracts/layers.toml:192-193`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-26 (git; el contrato no fecha cada frase)
- **Tipo**: principio candidato
- **Razón dada**: ninguna

### C-031

- **Afirmación**: El eje `bitacora` es el registro de lotes aplicados (before-image y hash posterior por documento) con que se deshace entre procesos; la cadena por hash está retirada.
- **Cita**: «el registro de lotes aplicados (before-image y hash posterior por documento) con que se deshace entre procesos; la cadena por hash retirada» — `contracts/layers.toml:320`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-26 (git; el contrato no fecha cada frase)
- **Tipo**: hecho de implementación
- **Razón dada**: ninguna

### C-032

- **Afirmación**: El eje `mcp` es transporte: traduce entre un agente y las operaciones de `api`.
- **Cita**: «Transporte, como `cli`: traduce entre un agente y las operaciones de `api`, y no contiene lógica que un programa necesite.» — `contracts/layers.toml:345-346`
  - También: «servir un store a un cliente MCP por stdio: lectura, propuesta y aplicación de cambios y registro de señales, sobre sldb.api» — `contracts/layers.toml:342`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-26 (git; el contrato no fecha cada frase)
- **Tipo**: hecho de implementación
- **Razón dada**: ninguna

### C-033

- **Afirmación**: El eje `codigo` no importa nada de sldb: es la superficie de entrada del código, como `core/ast` lo es del Markdown.
- **Cita**: «no importa nada de sldb: es la superficie de entrada del código, como `core/ast` lo es del Markdown» — `contracts/layers.toml:421`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-26 (git; el contrato no fecha cada frase)
- **Tipo**: hecho de implementación
- **Razón dada**: ninguna

### C-034

- **Afirmación**: El eje `anclaje` ancla una afirmación a un símbolo de código: graba lo visto, lo comprueba y reconecta lo que se movió.
- **Cita**: «anclar una afirmación a un símbolo de código: grabar lo visto, comprobarlo, reconectar lo que se movió; y exponer los facts de código con su span y source_hash» — `contracts/layers.toml:427`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-26 (git; el contrato no fecha cada frase)
- **Tipo**: hecho de implementación
- **Razón dada**: ninguna

### C-035

- **Afirmación**: El eje `cache` memoriza lo derivado y sabe cuándo invalidarlo.
- **Cita**: «memorizar lo derivado y saber cuándo invalidarlo» — `contracts/layers.toml:434`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-26 (git; el contrato no fecha cada frase)
- **Tipo**: hecho de implementación
- **Razón dada**: ninguna

### C-036

- **Afirmación**: El eje `federacion` encuentra almacenes, resuelve entre varios y ofrece la fachada de consulta.
- **Cita**: «encontrar almacenes, resolver entre varios y ofrecer la fachada de consulta» — `contracts/layers.toml:456`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-26 (git; el contrato no fecha cada frase)
- **Tipo**: hecho de implementación
- **Razón dada**: ninguna

### C-037

- **Afirmación**: Una unidad viable absorbe su propia variedad (lo que cambia dentro se repara dentro); un nivel de capa no tiene por qué hacerlo.
- **Cita**: «Una unidad viable absorbe su propia variedad —cuando algo cambia dentro, se repara dentro— y un nivel no tiene por qué.» — `contracts/layers.toml:536-538`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-26 (git; el contrato no fecha cada frase)
- **Tipo**: principio candidato
- **Razón dada**: «los seis niveles del DAG NO son las unidades.» — `contracts/layers.toml:535-536`

### C-038

- **Afirmación**: No hay versionado del formato de almacenamiento: la migración detecta versiones antiguas por la existencia de archivos.
- **Cita**: «no hay versionado del formato de almacenamiento.» — `contracts/layers.toml:775-776`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-26 (git; el contrato no fecha cada frase)
- **Tipo**: hecho de implementación
- **Razón dada**: «Con un número de versión sería una condición explícita en un solo lugar.» — `contracts/layers.toml:798`

### C-039

- **Afirmación**: Una regla de compatibilidad encontrada solo en comentarios de código: un hash ausente es desconocido, nunca «sin campos».
- **Cita**: ««tolerancia a almacenes escritos antes de `field_hashes`: absent is unknown, never no-fields»» — `contracts/layers.toml:794-795`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-26 (git; el contrato no fecha cada frase)
- **Tipo**: principio candidato
- **Razón dada**: ninguna

### C-040

- **Afirmación**: `compose_document` es una capacidad construida y no expuesta; el eje `enlaces` es una «capacidad sin superficie».
- **Cita**: «`compose_document` es una capacidad real que está construida y no expuesta. No es una sobra, es una superficie que falta.» — `contracts/layers.toml:719-721`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-26 (git; el contrato no fecha cada frase)
- **Tipo**: hecho de implementación
- **Razón dada**: ninguna

### C-041

- **Afirmación**: Hay operación para escribir los índices (`update_store_indexes`) y no para leerlos; deskops encadena tres lecturas y bajó a `store/io`.
- **Cita**: «Hay operación para escribir los índices y no para leerlos, y por eso el consumidor bajó a `store/io`.» — `contracts/layers.toml:819-820`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-26 (git; el contrato no fecha cada frase)
- **Tipo**: hecho de implementación
- **Razón dada**: «una operación de lectura que oculte la cadena; entonces las tres funciones vuelven a ser internas» — `contracts/layers.toml:822`

### C-042

- **Afirmación**: Criterio declarado para la función de auditoría de una unidad: `tests/<unidad>/` corre sola y pasa sin cargar las otras unidades; hoy es imposible.
- **Cita**: «`tests/<unidad>/` corre sola y pasa, sin cargar las otras unidades.» — `contracts/layers.toml:740`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-26 (git; el contrato no fecha cada frase)
- **Tipo**: pregunta abierta
- **Razón dada**: ninguna

### C-043

- **Afirmación**: El contrato exportado `sldb_kgdb_semantic_export` es un payload semántico versionado para la capa de grafo, sin raspar `.sldb/runtime`.
- **Cita**: «description: Versioned semantic store payload for the graph layer, without scraping .sldb/runtime internals.» — `contracts/integration.contract.yaml:24`
  - También: «consumes: []» — `contracts/integration.contract.yaml:8`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-10-19 (git)
- **Tipo**: hecho de implementación
- **Razón dada**: ninguna

### C-044

- **Afirmación**: Los índices derivados siguen versionados en `.sldb/` y chocan entre ramas que tocaron documentos distintos.
- **Cita**: «Dos ramas que tocaron documentos distintos chocan igual en los índices derivados que siguen versionados en `.sldb/`» — `AGENTS.md:8-9`
  - También: «Los shards de `.sldb/core/documents/<Modelo>/` se» — `AGENTS.md:11`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-16 (git)
- **Tipo**: hecho de implementación
- **Razón dada**: ninguna

### C-045

- **Afirmación**: Los shards por documento se mezclan limpios (un archivo por documento) y `.sldb_cache/` no se versiona.
- **Cita**: «mezclan limpios (un archivo por documento) y `.sldb_cache/` no se versiona.» — `AGENTS.md:12`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-16 (git)
- **Tipo**: hecho de implementación
- **Razón dada**: ninguna

### C-046

- **Afirmación**: `sldb stores rebuild-index` recalcula todos los hashes de los dos niveles desde los shards de documentos y el contrato de cada modelo.
- **Cita**: «todos los hashes de los dos niveles desde los shards de `.sldb/core/documents/` y el contrato» — `AGENTS.md:25`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-16 (git)
- **Tipo**: mecanismo
- **Razón dada**: ninguna

### C-047

- **Afirmación**: Un store por repositorio: `stores init` avisa cuando otra rama local ya tiene uno y en ese caso se mergea esa rama.
- **Cita**: «Un store por repositorio: `sldb stores init` avisa» — `AGENTS.md:38`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-16 (git)
- **Tipo**: decisión
- **Razón dada**: ninguna

### C-048

- **Afirmación**: Un conflicto en un shard de documento (las dos ramas cambiaron el mismo documento) es real y se resuelve en el Markdown, luego `stores update`.
- **Cita**: «cambiaron el mismo documento) es real: se resuelve el Markdown y se corre `sldb stores update`.» — `AGENTS.md:36`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-16 (git)
- **Tipo**: mecanismo
- **Razón dada**: ninguna

### C-049

- **Afirmación**: Todo lo modelado es dato en un store de SLDB, verificado por reglas; una tabla Markdown o un YAML privado a un paquete no es la alternativa.
- **Cita**: «Anything modeled is data in an SLDB store, checked by rules.» — `/home/jp/proyectos/SLDB_1/AGENTS.md:11`
  - También: «A Markdown table or a YAML private to one package is not the alternative.» — `/home/jp/proyectos/SLDB_1/AGENTS.md:11`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-25 (mtime del archivo; fuera de git)
- **Tipo**: principio candidato
- **Razón dada**: ninguna

### C-050

- **Afirmación**: Un estándar es una notación, no código: no hay `if` por notación en un renderizador o una vista; sldb posee el mecanismo y los contenidos son de specIR (decidido 2026-11-25, aún sin mover).
- **Cita**: «A standard (UML, BPMN, IFML, ORCA) is a notation, not code: no `if` per notation in a renderer or a view.» — `/home/jp/proyectos/SLDB_1/AGENTS.md:13`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-25 (mtime)
- **Tipo**: decisión
- **Razón dada**: ninguna

### C-051

- **Afirmación**: El store tiene una puerta: la API de sldb; `pron` está archivado y no se agregan usos; la API pasa a fastmcp tras una taxonomía de comandos (decidido 2026-11-25, no ejecutado).
- **Cita**: «The store has one door: `sldb`'s API.» — `/home/jp/proyectos/SLDB_1/AGENTS.md:14`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-25 (mtime)
- **Tipo**: decisión
- **Razón dada**: ninguna

### C-052

- **Afirmación**: Los diagramas se dibujan y editan en la vista de notación de graph_ui; los demás proyectos declaran y no dibujan.
- **Cita**: «Diagrams are drawn and edited in `graph_ui`'s notation view. Other projects declare (`SpecDoc`, `ViewDoc`, `NotationDoc`, `GlyphDoc`, `LinkDoc`); they do not draw.» — `/home/jp/proyectos/SLDB_1/AGENTS.md:12`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-25 (mtime)
- **Tipo**: decisión
- **Razón dada**: ninguna

### C-053

- **Afirmación**: Si sldb o graph_ui carece de algo genérico, se pide por su inbox del desk; no se construye en el consumidor.
- **Cita**: «If `sldb` or `graph_ui` lacks something generic, ask through its desk inbox» — `/home/jp/proyectos/SLDB_1/AGENTS.md:9`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-25 (mtime)
- **Tipo**: decisión
- **Razón dada**: ninguna

### C-054

- **Afirmación**: Paridad con una herramienta retirada significa las mismas capacidades, cada una con un test de aceptación; nunca el mismo código ni salida idéntica byte a byte.
- **Cita**: «Parity with a retired tool means the same capabilities, each with an acceptance test of what it does. Never the same code or byte-identical output.» — `/home/jp/proyectos/SLDB_1/AGENTS.md:16`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-25 (mtime)
- **Tipo**: principio candidato
- **Razón dada**: ninguna

### C-055

- **Afirmación**: Las interfaces son editores bajo un contrato (`sldb/surface`); el editor de texto de sldb y graph_ui son sus dos casos (decidido 2026-11-25, no ejecutado).
- **Cita**: «Interfaces are editors under one contract (`sldb/surface`)» — `/home/jp/proyectos/SLDB_1/AGENTS.md:15`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-25 (mtime)
- **Tipo**: decisión
- **Razón dada**: ninguna

### C-056

- **Afirmación**: El sistema no tolera código legado ni carpetas «compat»; el código sin uso se borra y Git lo conserva.
- **Cita**: «**No Legacy Code / Zero Noise:** The system does not tolerate legacy code or "compat" folders.» — `standards.md:7`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-09-15 (git)
- **Tipo**: principio candidato
- **Razón dada**: «Code that is no longer used must be completely deleted; Git will persist it if needed.» — `standards.md:7`

### C-057

- **Afirmación**: Toda transferencia de datos entre módulos debe usar subclases de Pydantic `BaseModel` o `StructuredNLDoc`.
- **Cita**: «**Pydantic-First Boundaries:** All inter-module data transfers must use Pydantic `BaseModel` (or `StructuredNLDoc`) subclasses.» — `standards.md:25`
  - También: «Never use `dict`, `Any`, or plain `str` to carry structured data across module boundaries.» — `standards.md:26`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-09-15 (git)
- **Tipo**: mecanismo
- **Razón dada**: ninguna

### C-058

- **Afirmación**: Ningún archivo debe exceder 100 líneas de código (sin docstrings ni imports).
- **Cita**: «**The 100-Line Rule:** No file should exceed 100 lines of code (excluding docstrings and imports).» — `standards.md:15`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-09-15 (git)
- **Tipo**: mecanismo
- **Razón dada**: ninguna

### C-059

- **Afirmación**: La tabla de cumplimiento de standards.md es una evaluación histórica y no una auditoría vigente.
- **Cita**: «Historical assessment, not a current audit.» — `standards.md:58`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-09-15 (git)
- **Tipo**: hecho de implementación
- **Razón dada**: ninguna

### C-060

- **Afirmación**: Un chequeo de salud del código es poder parsearlo a un diagrama de componentes legible; si sale «spaghetti», se refactoriza.
- **Cita**: «**Structural Visualizability:** A health check for the codebase is its ability to be parsed into a readable component diagram.» — `standards.md:9`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-09-15 (git)
- **Tipo**: principio candidato
- **Razón dada**: ninguna

### C-061

- **Afirmación**: El README declara el repositorio activo y remite a `contracts/identity.toml` como lugar donde se declara qué es y la frontera producto/autoaplicación.
- **Cita**: «> **Active.** A 2026-09-07 note declared this repository frozen and superseded by» — `README.md:1`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-25 (git)
- **Tipo**: hecho de implementación
- **Razón dada**: ninguna

### C-062

- **Afirmación**: El store es una base de datos de campos direccionables sobre Markdown: toda lectura, filtro o actualización pasa por una dirección y SLDB re-renderiza el archivo; no se edita a mano.
- **Cita**: «The store is a database of addressable fields over Markdown. Every field of every tracked document has an address, and every read, filter or update goes through that address. SLDB re-renders the file; you do not edit it by hand.» — `README.md:87`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-25 (git)
- **Tipo**: mecanismo
- **Razón dada**: ninguna

### C-063

- **Afirmación**: El `model_hash` es derivado: `sha256(roster_hash, contract_hash)`; ambos hijos se persisten junto a él.
- **Cita**: «`model_hash` is derived: `sha256(roster_hash, contract_hash)`.» — `README.md:385`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-25 (git)
- **Tipo**: mecanismo
- **Razón dada**: «so a node that disagrees can be attributed to one of them» — `README.md:386`

### C-064

- **Afirmación**: La cadena de hashes es un árbol de Merkle y las cachés lo usan como tal: `store_hash` dice si algo cambió, `model_hash` si cambió ese modelo, `source_hash` si cambió ese documento; una lectura desciende solo donde un hash se movió.
- **Cita**: «The hash chain is a Merkle tree, and the caches use it as one:» — `README.md:410`
  - También: «A read descends only where a hash moved.» — `README.md:412`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-25 (git)
- **Tipo**: mecanismo
- **Razón dada**: ninguna

### C-065

- **Afirmación**: Concesión al Markdown editado a mano: las hojas también se verifican por mtime y tamaño, de modo que una edición hecha a espaldas de sldb se ve antes de que `stores update` mueva su hash.
- **Cita**: «One concession to Markdown edited by hand: the leaves are also stat-ed» — `README.md:412-413`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-25 (git)
- **Tipo**: mecanismo
- **Razón dada**: ninguna

### C-066

- **Afirmación**: Si cambia `source_hash` y `content_hash` queda estable, es una mutación benigna de texto; si cambia `content_hash`, los valores de campo se editaron manualmente.
- **Cita**: «| source_hash changed, content_hash stable | Benign text mutation (e.g. a rendered date). No action needed. |» — `README.md:397`
  - También: «| content_hash changed | Field values were edited manually. |» — `README.md:398`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-25 (git)
- **Tipo**: mecanismo
- **Razón dada**: ninguna

### C-067

- **Afirmación**: Un cambio de contrato se reporta como categoría propia (`contract_mutation`) y no como documento dañado.
- **Cita**: «A contract change is reported as its own category (`contract_mutation`) rather than as a damaged document» — `README.md:404-405`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-25 (git)
- **Tipo**: mecanismo
- **Razón dada**: «the text on disk is exactly what it was, and the reader should be sent to the model, not to the file.» — `README.md:405-406`

### C-068

- **Afirmación**: Los dos archivos de caché son derivados y se pueden borrar libremente; viven fuera del repositorio.
- **Cita**: «The two cache files are derived; delete» — `README.md:429`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-25 (git)
- **Tipo**: mecanismo
- **Razón dada**: ninguna

### C-069

- **Afirmación**: Un modelo se define una vez, en el store que lo posee, y los demás lo heredan; un nombre simple siempre resuelve en el store local.
- **Cita**: «a model is defined once, in the store that owns it, and inherited by the others (below).» — `README.md:465-466`
  - También: «`alias:ref` reads the store linked **directly** as `alias` (links of links are not» — `README.md:480`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-25 (git)
- **Tipo**: mecanismo
- **Razón dada**: ninguna

### C-070

- **Afirmación**: El grafo tiene un nodo por nombre de modelo (`sldb://model/TaskDoc` es el mismo nodo en todo store); sobrescribir se hace extendiendo con otro nombre.
- **Cita**: «The graph has one node per model name (`sldb://model/TaskDoc` is the same node in every store)» — `README.md:529-530`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-25 (git)
- **Tipo**: mecanismo
- **Razón dada**: «so a local class under the owner's name would merge with it there.» — `README.md:530-531`

### C-071

- **Afirmación**: Las relaciones entre modelos no se guardan en el índice: se derivan al consultar desde la jerarquía de clases Python; la clase Pydantic es la única fuente de verdad del esquema y la semántica.
- **Cita**: «Model relationships (`inherits`, `has_many`) are **not** stored in the index» — `README.md:546`
  - También: «the Pydantic class is the single source of truth for schema and semantics.» — `README.md:546`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-25 (git)
- **Tipo**: mecanismo
- **Razón dada**: ninguna

### C-072

- **Afirmación**: SLDB trata stores/models/docs como operación genérica; herramientas de flujo como deskops poseen la semántica de nivel superior y llaman a SLDB solo para resolver, renderizar, validar, escribir y trackear.
- **Cita**: «SLDB treats this as a generic stores/models/docs operation. Workflow tools such as `deskops` should own higher-level semantics» — `README.md:542`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-25 (git)
- **Tipo**: decisión
- **Razón dada**: ninguna

### C-073

- **Afirmación**: Todo campo de `StructuredNLDoc` debe definir un `description` no vacío; las descripciones son parte del contrato del modelo.
- **Cita**: «Every `StructuredNLDoc` field must define a non-empty Pydantic `description`. Treat those descriptions as part of the model contract: they act as cues for humans reading the schema and for LLMs generating or editing documents around it.» — `README.md:124`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-25 (git)
- **Tipo**: mecanismo
- **Razón dada**: «they act as cues for humans reading the schema and for LLMs generating or editing documents around it.» — `README.md:124`

### C-074

- **Afirmación**: `sldb serve` expone el store por HTTP para que las UIs nunca toquen Markdown directamente; escriben por payload y SLDB re-renderiza y verifica el round-trip.
- **Cita**: «`sldb serve` exposes the store over HTTP so that UIs never touch Markdown directly» — `README.md:217`
  - También: «> **Decided 2026-11-25, not executed:** this HTTP server is to be replaced by one fastmcp server declared from a» — `README.md:213`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-25 (git)
- **Tipo**: mecanismo
- **Razón dada**: ninguna

### C-075

- **Afirmación**: Dentro del `hum-ecosystem`, SLDB es la capa de renderizado y navegación legible sobre la semántica canónica de `specYaml`, y no debe competir con `specyaml/` como contrato de verdad semántica.
- **Cita**: «Within the `hum-ecosystem`, SLDB is the human-readable rendering and navigation layer over canonical `specYaml` semantics.» — `README.md:29`
  - También: «but it should not compete with `specyaml/` as the semantic source-of-truth contract.» — `README.md:29`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-25 (git; la frase es anterior, sin fecha propia)
- **Tipo**: principio candidato
- **Razón dada**: ninguna

### C-076

- **Afirmación**: Primera característica listada del README: mapeo bidireccional entre Markdown y Pydantic (sincronía estructural).
- **Cita**: «- **Structural Synchronicity:** Bi-directional mapping between Markdown and Pydantic.» — `README.md:35`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-25 (git)
- **Tipo**: hecho de implementación
- **Razón dada**: ninguna

### C-077

- **Afirmación**: Decisión del dueño: el pasado del árbol del store se pregunta a git, y eso exige que los shards de `core/` estén versionados.
- **Cita**: «Decisión del dueño (2026-10-29): el pasado del árbol del store se pregunta a git, y eso exige que los shards de `core/` estén versionados.» — `docs/architecture/derived-store-boundary.md:3-4`
- **Quién lo dice**: dueño (2026-10-29)
- **Fecha**: 2026-11-04 (estado: implementado)
- **Tipo**: decisión
- **Razón dada**: «eso exige que los shards de `core/` estén versionados.» — `docs/architecture/derived-store-boundary.md:4`

### C-078

- **Afirmación**: Es fuente: los Markdown escritos o editados por personas y agentes, el código y los modelos Python, y `.sldb/store.yaml`.
- **Cita**: «**Fuente:** los Markdown escritos o editados por personas y agentes» — `docs/architecture/derived-store-boundary.md:47`
  - También: «y `.sldb/store.yaml`, que declara qué modelos se registran, qué stores se enlazan, qué» — `docs/architecture/derived-store-boundary.md:49`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-04
- **Tipo**: principio candidato
- **Razón dada**: ninguna

### C-079

- **Afirmación**: El índice de `.sldb/core/` se deriva de la fuente y `stores build` lo reconstruye, pero se versiona.
- **Cita**: «se deriva de la fuente y `stores build` lo reconstruye, pero se versiona porque su historia es la historia del árbol» — `docs/architecture/derived-store-boundary.md:53-54`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-04
- **Tipo**: decisión
- **Razón dada**: «porque su historia es la historia del árbol» — `docs/architecture/derived-store-boundary.md:54`

### C-080

- **Afirmación**: La caché `.sldb_cache/` se deriva del índice y de la fuente, no guarda nada que no se pueda recomputar y no se versiona; borrarla y reconstruir la trae de vuelta.
- **Cita**: «**Caché (`.sldb_cache/`):** se deriva del índice y de la fuente, no guarda nada que no se pueda recomputar y no se versiona.» — `docs/architecture/derived-store-boundary.md:58-59`
  - También: «`tests/store/test_runtime_wiped.py` lo prueba.» — `docs/architecture/derived-store-boundary.md:60`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-04
- **Tipo**: principio candidato
- **Razón dada**: ninguna

### C-081

- **Afirmación**: Nada de `.sldb/` se escribe en una lectura; las cachés de proceso viven en `$XDG_CACHE_HOME/sldb`, fuera del repo.
- **Cita**: «Nada de `.sldb/` se escribe en una lectura» — `docs/architecture/derived-store-boundary.md:36-37`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-04
- **Tipo**: principio candidato
- **Razón dada**: ninguna

### C-082

- **Afirmación**: Costo asumido de versionar el índice: un cambio de un campo derivado reescribe muchos shards.
- **Cita**: «un cambio de un campo derivado reescribe muchos shards, y ese ruido es lo que git versiona.» — `docs/architecture/derived-store-boundary.md:10`
  - También: «archivos bajo `.sldb/`, 66dac43b tocando 5.045 por un hash) sigue siendo el costo asumido:» — `docs/architecture/derived-store-boundary.md:9`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-04
- **Tipo**: decisión
- **Razón dada**: ninguna

### C-083

- **Afirmación**: `stores check` da error `stores/core_ignored` si git ignora `.sldb/core/` o `.sldb/store.yaml`.
- **Cita**: «el pasado del store se lee de git, así que nada de `.sldb/` puede estar ignorado;» — `docs/architecture/derived-store-boundary.md:78-79`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-04
- **Tipo**: mecanismo
- **Razón dada**: «el pasado del store se lee de git, así que nada de `.sldb/` puede estar ignorado;» — `docs/architecture/derived-store-boundary.md:78-79`

### C-084

- **Afirmación**: Un clon solo de sldb no resuelve los 15 modelos heredados de deskops: el CI necesita deskops al lado; los modelos de pron se heredan de `../pron/.sldb`.
- **Cita**: «Un clon solo de sldb no los resuelve: el CI necesita deskops al lado, con la misma ruta relativa.» — `docs/architecture/derived-store-boundary.md:107-108`
  - También: «Los cinco stores de SLDB_1 (deskops, sldb, spec2viz, pron, scion) se migran con este» — `docs/architecture/derived-store-boundary.md:100`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-04
- **Tipo**: hecho de implementación
- **Razón dada**: ninguna

### C-085

- **Afirmación**: El dueño decidió la opción (b): el pasado del árbol es la historia de git de sus shards, y el journal se retira.
- **Cita**: «El dueño decidió el 2026-10-29 la opción (b) de la propuesta del 2026-10-19: el pasado del árbol es la historia de git de sus shards.» — `docs/architecture/journal-authority.md:3-4`
- **Quién lo dice**: dueño (2026-10-29)
- **Fecha**: 2026-11-04 (estado: implementado)
- **Tipo**: decisión
- **Razón dada**: «el journal no tiene función y se retira: ninguna escritura lo produce,» — `docs/architecture/journal-authority.md:5-6`

### C-086

- **Afirmación**: Se acepta perder el quién y el cuándo por escritura sin commit y los valores previo y nuevo de cada operación.
- **Cita**: «Lo que se pierde respecto del journal viejo, y se acepta:» — `docs/architecture/journal-authority.md:28`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-04
- **Tipo**: decisión
- **Razón dada**: ninguna

### C-087

- **Afirmación**: El journal de escrituras sueltas sigue retirado; vuelve, extendiendo el mismo sustrato, el registro de lotes de `apply_batch` con before-image y `after_hash` por documento, fuera del hash del store.
- **Cita**: «El journal de escrituras sueltas sigue retirado.» — `docs/architecture/journal-authority.md:61`
  - También: «No cuenta en el hash del store (`store_index` hashea solo» — `docs/architecture/journal-authority.md:66`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-26
- **Tipo**: hecho de implementación
- **Razón dada**: ninguna

### C-088

- **Afirmación**: `undo_batches` revierte lotes en una transacción y, si el hash actual de un documento difiere del que dejó el lote, lanza `ConflictError` sin escribir nada.
- **Cita**: «si el hash actual de un documento difiere del que el lote dejó, `ConflictError` y no escribe nada» — `docs/architecture/journal-authority.md:70-71`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-26
- **Tipo**: mecanismo
- **Razón dada**: ninguna

### C-089

- **Afirmación**: SLDB es un producto con dos capas internas, de texto y de grafo; KGDB deja de ser producto separado.
- **Cita**: «**SLDB is one product with two internal layers: a text layer and a graph layer.**» — `docs/architecture/sldb-absorbs-kgdb.md:33`
- **Quién lo dice**: documento (autor sin nombre); el encabezado atribuye la decisión al dueño (2026-09-20; Status: Accepted)
- **Fecha**: 2026-09-20
- **Tipo**: decisión
- **Razón dada**: «- The typed graph was never independent of the store.» — `docs/architecture/sldb-absorbs-kgdb.md:17`

### C-090

- **Afirmación**: El grafo tipado era una proyección con su propio proceso, no una segunda fuente de verdad.
- **Cita**: «The graph was a projection with its own process, not a second source of truth.» — `docs/architecture/sldb-absorbs-kgdb.md:18-19`
- **Quién lo dice**: documento (autor sin nombre); el encabezado atribuye la decisión al dueño (2026-09-20; Status: Accepted)
- **Fecha**: 2026-09-20
- **Tipo**: principio candidato
- **Razón dada**: «Keeping the projection outside the store cost a whole freshness protocol» — `docs/architecture/sldb-absorbs-kgdb.md:20`

### C-091

- **Afirmación**: Una feature debe responder si trata de lo que un documento dice o de lo que el corpus implica; la respuesta elige un módulo, no un repositorio.
- **Cita**: «A feature still has to answer the old question — *is this about what a document says, or about what the corpus implies?* — but the answer now selects a module, not a repository.» — `docs/architecture/sldb-absorbs-kgdb.md:45-46`
- **Quién lo dice**: documento (autor sin nombre); el encabezado atribuye la decisión al dueño (2026-09-20; Status: Accepted)
- **Fecha**: 2026-09-20
- **Tipo**: principio candidato
- **Razón dada**: ninguna

### C-092

- **Afirmación**: El índice de aristas se reconstruye con la misma escritura que cambia el documento, con la misma clave de hash; un recorrido es tan fiable como leer un campo.
- **Cita**: «the edge index is rebuilt by the same write that changes the document, keyed by the same `hash_c`. A traversal is now as trustworthy as reading a field.» — `docs/architecture/sldb-absorbs-kgdb.md:52-53`
- **Quién lo dice**: documento (autor sin nombre); el encabezado atribuye la decisión al dueño (2026-09-20; Status: Accepted)
- **Fecha**: 2026-09-20
- **Tipo**: decisión
- **Razón dada**: «That prohibition existed because the graph was a cache that could disagree» — `docs/architecture/sldb-absorbs-kgdb.md:51`

### C-093

- **Afirmación**: Toda escritura por `sldb.api` queda registrada por SLDB en un journal por store encadenado por hash.
- **Cita**: «Every write that goes through `sldb.api` is recorded by SLDB, in a per-store journal chained by hash.» — `docs/architecture/sldb-absorbs-kgdb.md:66`
- **Quién lo dice**: documento (autor sin nombre); el encabezado atribuye la decisión al dueño (2026-09-20; Status: Accepted)
- **Fecha**: 2026-09-20
- **Tipo**: decisión
- **Razón dada**: «a write from the CLI, from `graph_ui`, from an MCP tool or from a library consumer left» — `docs/architecture/sldb-absorbs-kgdb.md:68`

### C-094

- **Afirmación**: pron no es la puerta al mundo sino una manera de hablarle; lo que no es de pron (direccionar, leer documentos y grafo, MCP de lectura) se mueve a SLDB.
- **Cita**: «pron is not the door to the world; it is one way of speaking to it.» — `docs/architecture/sldb-absorbs-kgdb.md:83`
  - También: «- Supersedes: the section "pron is a semantic shell" of [SLDB Absorbs KGDB](sldb-absorbs-kgdb.md)» — `docs/architecture/pron-is-archived.md:6`
- **Quién lo dice**: documento (autor sin nombre); el encabezado atribuye la decisión al dueño (2026-09-20; Status: Accepted)
- **Fecha**: 2026-09-20
- **Tipo**: decisión
- **Razón dada**: ninguna

### C-095

- **Afirmación**: Los análisis de grafo excluyen por defecto las relaciones derivadas; sin indicación recorren las autoradas.
- **Cita**: «Derived relations are excluded by default.» — `docs/architecture/sldb-absorbs-kgdb.md:152`
- **Quién lo dice**: documento (autor sin nombre); el encabezado atribuye la decisión al dueño (2026-09-20; Status: Accepted)
- **Fecha**: 2026-09-20
- **Tipo**: decisión
- **Razón dada**: «so a path or a ranking over the derived spine is a truism.» — `docs/architecture/sldb-absorbs-kgdb.md:154-155`

### C-096

- **Afirmación**: SLDB sigue respondiendo lo que los documentos del ecosistema dicen e implican entre sí; nada de esto lo vuelve una base de datos de grafos.
- **Cita**: «The ADR boundary holds: SLDB still answers what the ecosystem's documents say and imply about each other.» — `docs/architecture/sldb-absorbs-kgdb.md:175-176`
  - También: «Nothing here makes sldb a graph database, and the snapshot format is unchanged.» — `docs/architecture/sldb-absorbs-kgdb.md:177`
- **Quién lo dice**: documento (autor sin nombre); el encabezado atribuye la decisión al dueño (2026-09-20; Status: Accepted)
- **Fecha**: 2026-09-20
- **Tipo**: principio candidato
- **Razón dada**: ninguna

### C-097

- **Afirmación**: La enmienda del mismo ADR revierte la cláusula «sin networkx»: networkx pasa a ser dependencia dura.
- **Cita**: «`networkx>=3.0` is a hard dependency: pure Python, no compiled extensions.» — `docs/architecture/sldb-absorbs-kgdb.md:169`
- **Quién lo dice**: documento (autor sin nombre); el encabezado atribuye la decisión al dueño (2026-09-20; Status: Accepted)
- **Fecha**: 2026-09-20 (enmienda, «Four days after the fusion»)
- **Tipo**: decisión
- **Razón dada**: «The reason for the prohibition was the dependency, and the dependency arrived anyway.» — `docs/architecture/sldb-absorbs-kgdb.md:132`

### C-098

- **Afirmación**: El ADR que repartía texto (SLDB) y grafo (KGDB) en dos productos está reemplazado por «SLDB Absorbs KGDB».
- **Cita**: «- Status: Superseded by [SLDB Absorbs KGDB](sldb-absorbs-kgdb.md) (2026-09-20)» — `docs/architecture/sldb-text-layer-vs-kgdb-graph-layer.md:3`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-06-19 (fecha del ADR; reemplazado 2026-09-20)
- **Tipo**: hecho de implementación
- **Razón dada**: ninguna

### C-099

- **Afirmación**: La fuente de verdad de muchos artefactos de conocimiento debe seguir siendo un documento legible y no un registro de grafo.
- **Cita**: «The source of truth for many knowledge artifacts should remain a readable document rather than a graph record.» — `docs/architecture/sldb-text-layer-vs-kgdb-graph-layer.md:87`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-06-19 (ADR reemplazado; no es autoridad vigente)
- **Tipo**: principio candidato
- **Razón dada**: «If the graph becomes the authoring center, the system risks losing readability, local editability, and stable textual intent.» — `docs/architecture/sldb-text-layer-vs-kgdb-graph-layer.md:89`

### C-100

- **Afirmación**: pron queda archivado; la puerta a un store es la API de SLDB, para interfaces y agentes.
- **Cita**: «pron is archived: no new work, the code stays as reference. The door to a store is the SLDB API, for interfaces and for agents.» — `docs/architecture/pron-is-archived.md:28-29`
- **Quién lo dice**: documento (autor sin nombre); el encabezado atribuye la decisión al dueño (2026-11-25; Status: Accepted, not yet executed in code)
- **Fecha**: 2026-11-25
- **Tipo**: decisión
- **Razón dada**: «- pron's suite is red against current SLDB, with a task blocked since 2026-11-16.» — `docs/architecture/pron-is-archived.md:20`

### C-101

- **Afirmación**: Pasa a SLDB rechazar una relación antes de escribirla, por sus tipos, cardinalidad y condición; hoy SLDB la detecta después.
- **Cita**: «Rejecting a relation before it is written, by its types, cardinality and condition. SLDB detects it afterwards today (`check_edges`).» — `docs/architecture/pron-is-archived.md:33-34`
- **Quién lo dice**: documento (autor sin nombre); el encabezado atribuye la decisión al dueño (2026-11-25; Status: Accepted, not yet executed in code)
- **Fecha**: 2026-11-25
- **Tipo**: decisión
- **Razón dada**: «What moves to SLDB, because editing from an interface needs it:» — `docs/architecture/pron-is-archived.md:31`

### C-102

- **Afirmación**: Pasan a SLDB un registro persistente de movimientos y el deshacer entre sesiones; el deshacer MCP de SLDB es hoy por sesión y en memoria.
- **Cita**: «A persistent ledger of moves, and undo across sessions. SLDB's MCP undo is per session and in memory.» — `docs/architecture/pron-is-archived.md:36-37`
- **Quién lo dice**: documento (autor sin nombre); el encabezado atribuye la decisión al dueño (2026-11-25; Status: Accepted, not yet executed in code)
- **Fecha**: 2026-11-25
- **Tipo**: decisión
- **Razón dada**: ninguna

### C-103

- **Afirmación**: SLDB conserva el mecanismo (NotationDoc, GlyphDoc, LinkDoc, PaletteDoc, SpecDoc, SpecNodeDoc, ViewDoc, resolver y validar una vista) y specIR posee el contenido (notaciones de estándares o dominios).
- **Cita**: «- **SLDB keeps the mechanism**: `NotationDoc`, `GlyphDoc`, `LinkDoc`, `PaletteDoc`, `SpecDoc`,» — `docs/architecture/mechanism-in-sldb-content-in-specir.md:21`
- **Quién lo dice**: documento (autor sin nombre); el encabezado atribuye la decisión al dueño (2026-11-25; Status: Accepted, not yet executed)
- **Fecha**: 2026-11-25
- **Tipo**: decisión
- **Razón dada**: «"everything that is a semantic model projected into specs goes to specIR; the mechanism for that» — `docs/architecture/mechanism-in-sldb-content-in-specir.md:16`

### C-104

- **Afirmación**: Un estándar es una notación, nunca código: no hay rama por notación en un resolvedor, una vista o un renderizador.
- **Cita**: «A standard is a notation, never code: no branch per notation in a resolver, a view or a renderer.» — `docs/architecture/mechanism-in-sldb-content-in-specir.md:26`
- **Quién lo dice**: documento (autor sin nombre); el encabezado atribuye la decisión al dueño (2026-11-25; Status: Accepted, not yet executed)
- **Fecha**: 2026-11-25
- **Tipo**: principio candidato
- **Razón dada**: ninguna

### C-105

- **Afirmación**: Las notaciones builtin y `diagram_specs` salen de SLDB (aún no ejecutado).
- **Cita**: «- The builtin notations and `diagram_specs` move out of SLDB.» — `docs/architecture/mechanism-in-sldb-content-in-specir.md:32`
- **Quién lo dice**: documento (autor sin nombre); el encabezado atribuye la decisión al dueño (2026-11-25; Status: Accepted, not yet executed)
- **Fecha**: 2026-11-25
- **Tipo**: decisión
- **Razón dada**: ninguna

### C-106

- **Afirmación**: SLDB debe tres piezas de mecanismo: una notación que declare qué estándar implementa, un documento sin glifo reportado como hueco, y un predicado de regla sobre tags semánticos de modelo.
- **Cita**: «SLDB still owes three pieces of mechanism: a notation declaring which standard it implements,» — `docs/architecture/mechanism-in-sldb-content-in-specir.md:37`
- **Quién lo dice**: documento (autor sin nombre); el encabezado atribuye la decisión al dueño (2026-11-25; Status: Accepted, not yet executed)
- **Fecha**: 2026-11-25
- **Tipo**: pregunta abierta
- **Razón dada**: ninguna

### C-107

- **Afirmación**: SLDB tiene cuatro caras (api, CLI, `sldb serve`, `sldb mcp`) que nunca se planificaron juntas, con nombres distintos y subconjuntos distintos.
- **Cita**: «SLDB grew four faces that were never planned together.» — `docs/architecture/one-command-taxonomy-served-by-fastmcp.md:10`
  - También: «Names differ between faces and each covers a different subset.» — `docs/architecture/one-command-taxonomy-served-by-fastmcp.md:19`
- **Quién lo dice**: documento (autor sin nombre); el encabezado atribuye la decisión al dueño (2026-11-25; Status: Accepted; kept in the drawer, not started)
- **Fecha**: 2026-11-25 (medido ese día)
- **Tipo**: hecho de implementación
- **Razón dada**: ninguna

### C-108

- **Afirmación**: Diagnóstico del dueño: no hay taxonomía de comandos.
- **Cita**: «The owner's diagnosis: there is no command taxonomy.» — `docs/architecture/one-command-taxonomy-served-by-fastmcp.md:22`
- **Quién lo dice**: dueño (2026-11-25, fecha del ADR; el texto no da otra)
- **Fecha**: 2026-11-25
- **Tipo**: principio candidato
- **Razón dada**: «not maintaining that code, code mode, an interface agents» — `docs/architecture/one-command-taxonomy-served-by-fastmcp.md:23`

### C-109

- **Afirmación**: Primero una taxonomía: una tabla de operaciones, cada una con sustantivo, verbo, si lee o escribe y su nivel de permiso; el dueño la aprueba.
- **Cita**: «1. **A taxonomy first**: one table of operations, each with a noun, a verb, whether it reads or writes, and its permission level.» — `docs/architecture/one-command-taxonomy-served-by-fastmcp.md:28-29`
- **Quién lo dice**: documento (autor sin nombre); el encabezado atribuye la decisión al dueño (2026-11-25; Status: Accepted; kept in the drawer, not started)
- **Fecha**: 2026-11-25
- **Tipo**: decisión
- **Razón dada**: ninguna

### C-110

- **Afirmación**: Un servidor FastMCP declara cada operación una vez; las interfaces pasan a ser clientes de ese servidor y `sldb serve` se retira.
- **Cita**: «2. **One FastMCP server** declares each operation once.» — `docs/architecture/one-command-taxonomy-served-by-fastmcp.md:31`
  - También: «3. **Interfaces become clients** of that server, and `sldb serve` is retired.» — `docs/architecture/one-command-taxonomy-served-by-fastmcp.md:32`
- **Quién lo dice**: documento (autor sin nombre); el encabezado atribuye la decisión al dueño (2026-11-25; Status: Accepted; kept in the drawer, not started)
- **Fecha**: 2026-11-25
- **Tipo**: decisión
- **Razón dada**: ninguna

### C-111

- **Afirmación**: `surface` es un contrato (cómo se construye un editor), no una aplicación; los dos casos son el editor de texto de SLDB y el editor de grafos graph_ui.
- **Cita**: «- **`surface` is a contract, not an application**: how an editor is built.» — `docs/architecture/surface-is-an-editor-contract.md:30`
- **Quién lo dice**: documento (autor sin nombre); el encabezado atribuye la decisión al dueño (2026-11-25; Status: Accepted, not yet executed)
- **Fecha**: 2026-11-25
- **Tipo**: decisión
- **Razón dada**: ninguna

### C-112

- **Afirmación**: La validación vive en SLDB: un editor propone, SLDB acepta o rechaza con una razón.
- **Cita**: «- **Validation lives in SLDB.** An editor proposes; SLDB accepts or rejects with a reason.» — `docs/architecture/surface-is-an-editor-contract.md:47`
- **Quién lo dice**: documento (autor sin nombre); el encabezado atribuye la decisión al dueño (2026-11-25; Status: Accepted, not yet executed)
- **Fecha**: 2026-11-25
- **Tipo**: principio candidato
- **Razón dada**: ninguna

### C-113

- **Afirmación**: SLDB exige un round trip exacto sobre offsets de caracteres, por lo que no se fuerza el editor Lexical (árbol de nodos que reserializa Markdown) sobre los documentos.
- **Cita**: «exact round trip over character offsets.» — `docs/architecture/surface-is-an-editor-contract.md:50`
- **Quién lo dice**: documento (autor sin nombre); el encabezado atribuye la decisión al dueño (2026-11-25; Status: Accepted, not yet executed)
- **Fecha**: 2026-11-25
- **Tipo**: principio candidato
- **Razón dada**: «it is a node tree that reserialises Markdown, and SLDB requires an» — `docs/architecture/surface-is-an-editor-contract.md:49`

### C-114

- **Afirmación**: El agente en una conversación llega al store por el MCP de SLDB, la misma puerta que las interfaces.
- **Cita**: «- **The agent in a conversation reaches the store through SLDB's MCP**, the same door as the interfaces.» — `docs/architecture/surface-is-an-editor-contract.md:51-52`
- **Quién lo dice**: documento (autor sin nombre); el encabezado atribuye la decisión al dueño (2026-11-25; Status: Accepted, not yet executed)
- **Fecha**: 2026-11-25
- **Tipo**: decisión
- **Razón dada**: ninguna

### C-115

- **Afirmación**: Un editor lee y escribe solo por el cliente único de la API de SLDB (en el «Draft of the contract», propuesto en la sesión y no decidido).
- **Cita**: «2. reads and writes only through the single client of the SLDB API;» — `docs/architecture/surface-is-an-editor-contract.md:61`
  - También: «Proposed in the session, not yet decided. An editor:» — `docs/architecture/surface-is-an-editor-contract.md:58`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-25
- **Tipo**: pregunta abierta
- **Razón dada**: ninguna

### C-116

- **Afirmación**: La vista de documento de `surface` guarda un payload, nunca Markdown.
- **Cita**: «it saves a payload, never Markdown.» — `docs/architecture/surface-is-an-editor-contract.md:25`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-25
- **Tipo**: hecho de implementación
- **Razón dada**: ninguna

### C-117

- **Afirmación**: Estado Draft: al dueño le gustó la idea de dos espacios de direcciones bajo el store pero no aceptó la decisión ni su ejecución; la gramática puede cambiar con la revisión del modelo y las operaciones.
- **Cita**: «- Status: Draft. The owner liked the idea of two address spaces under the store (2026-11-25) but has not accepted this decision nor its execution:» — `docs/architecture/one-address-grammar-two-spaces.md:3-4`
  - También: «Points 4 and 5 (models qualified by store, edges to any structural address) were confirmed by the» — `docs/architecture/one-address-grammar-two-spaces.md:5-6`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-25 (corregido 2026-11-26)
- **Tipo**: pregunta abierta
- **Razón dada**: ninguna

### C-118

- **Afirmación**: Hay dos espacios de direcciones, estructural y semántico, bajo el espacio de nombres que da un store e independientes de dónde vive algo en disco.
- **Cita**: «1. **Two address spaces, both under the namespace a store gives**» — `docs/architecture/one-address-grammar-two-spaces.md:39`
- **Quién lo dice**: documento (autor sin nombre); Draft
- **Fecha**: 2026-11-25
- **Tipo**: decisión
- **Razón dada**: «locations: a document can move without changing what it is.» — `docs/architecture/one-address-grammar-two-spaces.md:25`

### C-119

- **Afirmación**: La dirección estructural es la posición de una cosa en el árbol de contención del store; una cosa tiene una, una dirección nombra una cosa, y es su identidad.
- **Cita**: «the position of a thing in the containment tree of the store. One thing has one structural address and one address names one thing. It is its identity.» — `docs/architecture/one-address-grammar-two-spaces.md:41-42`
- **Quién lo dice**: documento (autor sin nombre); Draft
- **Fecha**: 2026-11-25
- **Tipo**: principio candidato
- **Razón dada**: ninguna

### C-120

- **Afirmación**: Una ruta de archivo y una referencia `module:Class` se usan como direcciones pero son ubicaciones: un documento puede moverse sin cambiar lo que es.
- **Cita**: «A file path and a `module:Class` reference are used as if they were addresses. They are» — `docs/architecture/one-address-grammar-two-spaces.md:24`
- **Quién lo dice**: documento (autor sin nombre); Draft
- **Fecha**: 2026-11-25
- **Tipo**: principio candidato
- **Razón dada**: ninguna

### C-121

- **Afirmación**: Los modelos se califican por el store que los posee; esto revierte la regla de «un vocabulario entre stores» para modelos.
- **Cita**: «4. **Models are qualified by the store that owns them** (`deskops:st/TaskDoc`).» — `docs/architecture/one-address-grammar-two-spaces.md:65`
  - También: «This reverts the "one vocabulary across stores" rule for models» — `docs/architecture/one-address-grammar-two-spaces.md:65-66`
- **Quién lo dice**: dueño (2026-11-26; el encabezado dice que los puntos 4 y 5 fueron confirmados por el dueño)
- **Fecha**: 2026-11-26
- **Tipo**: decisión
- **Razón dada**: ninguna

### C-122

- **Afirmación**: Una arista puede terminar en cualquier dirección estructural, no solo en un documento.
- **Cita**: «5. **An edge may end at any structural address**, not only at a document.» — `docs/architecture/one-address-grammar-two-spaces.md:69`
- **Quién lo dice**: dueño (2026-11-26; confirmado según el encabezado)
- **Fecha**: 2026-11-26
- **Tipo**: decisión
- **Razón dada**: ninguna

### C-123

- **Afirmación**: La compatibilidad con los ids actuales no es una restricción del diseño; lo que tenga que migrar, migra.
- **Cita**: «7. **What has to migrate, migrates.** Compatibility with the current ids is not a constraint» — `docs/architecture/one-address-grammar-two-spaces.md:75`
- **Quién lo dice**: dueño (2026-11-25 según el texto «(owner, 2026-11-25)»)
- **Fecha**: 2026-11-25
- **Tipo**: decisión
- **Razón dada**: ninguna

### C-124

- **Afirmación**: Cada anillo importa solo de los de adentro; las caras llaman a la operación completa (revisar y escribir), nunca a la escritura sola.
- **Cita**: «Cada anillo importa solo de los de adentro. Las caras llaman a la operación completa (revisar y escribir), nunca a la escritura sola.» — `docs/spec/mecanismos/anillos.md:8-9`
- **Quién lo dice**: documento (autor sin nombre); el encabezado dice «reparto confirmado por JP el 2026-11-27 ("demosle")»
- **Fecha**: 2026-11-27
- **Tipo**: mecanismo
- **Razón dada**: ninguna

### C-125

- **Afirmación**: Un documento no necesita modelo para existir; el anillo 0 trabaja con cualquier fuente como árbol, Markdown o código, y puede escribirla.
- **Cita**: «Un documento no necesita modelo para existir.» — `docs/spec/mecanismos/anillos.md:26`
- **Quién lo dice**: dueño (2026-11-26 y 27, según el título de la sección «Lo que lo sostiene (JP, 2026-11-26 y 27)»)
- **Fecha**: 2026-11-27
- **Tipo**: principio candidato
- **Razón dada**: ninguna

### C-126

- **Afirmación**: Una fuente puede cambiar sin pasar por sldb; por eso la lógica es una sola: se ve un cambio y el anillo 1 lo revisa.
- **Cita**: «Una fuente puede cambiar sin pasar por sldb. Por eso la lógica es una sola: se ve un cambio y el anillo 1 lo revisa.» — `docs/spec/mecanismos/anillos.md:28-29`
- **Quién lo dice**: dueño (2026-11-26 y 27)
- **Fecha**: 2026-11-27
- **Tipo**: principio candidato
- **Razón dada**: «Por eso la lógica es una sola» — `docs/spec/mecanismos/anillos.md:28`

### C-127

- **Afirmación**: No todo documento se sigue completo: sldb guarda lo que sigue (qué marcó, sus hashes, sus relaciones), no una copia de las fuentes.
- **Cita**: «No todo documento se sigue completo. sldb guarda lo que sigue (qué marcó, sus hashes, sus relaciones), no una copia de las fuentes; por eso compara hashes y no archivos enteros.» — `docs/spec/mecanismos/anillos.md:31-32`
- **Quién lo dice**: dueño (2026-11-26 y 27)
- **Fecha**: 2026-11-27
- **Tipo**: principio candidato
- **Razón dada**: «por eso compara hashes y no archivos enteros.» — `docs/spec/mecanismos/anillos.md:32`

### C-128

- **Afirmación**: El anillo 0b tiene una sola puerta de persistencia y una sola puerta de grafo; hoy no existen como tales.
- **Cita**: «El anillo 0b tiene una sola puerta de persistencia y una sola puerta de grafo. Hoy no existen como tales.» — `docs/spec/mecanismos/anillos.md:36-37`
- **Quién lo dice**: documento (autor sin nombre); reparto confirmado por JP 2026-11-27
- **Fecha**: 2026-11-27
- **Tipo**: decisión
- **Razón dada**: ninguna

### C-129

- **Afirmación**: La persistencia guarda primero lo propio de sldb (nodos seguidos, hashes, anclajes, relaciones) y también tiene que poder guardar documentos enteros, por nodos; tiene que poder correr sobre Postgres en el corto plazo.
- **Cita**: «También tiene que poder guardar documentos enteros, por nodos, aunque no es su primera función (JP, 2026-11-27).» — `docs/spec/mecanismos/anillos.md:39-40`
  - También: «Tiene que poder correr sobre Postgres en el corto plazo (JP).» — `docs/spec/mecanismos/anillos.md:40`
- **Quién lo dice**: dueño (2026-11-27)
- **Fecha**: 2026-11-27
- **Tipo**: decisión
- **Razón dada**: ninguna

### C-130

- **Afirmación**: El árbol es el árbol de Merkle de los hashes: la forma barata de detectar mutaciones; está listado bajo «Abierto».
- **Cita**: «El árbol es el árbol de Merkle de los hashes: la forma barata de detectar mutaciones (JP).» — `docs/spec/mecanismos/anillos.md:48`
- **Quién lo dice**: dueño (2026-11-27, con la marca (JP); listado en la sección «Abierto»)
- **Fecha**: 2026-11-27
- **Tipo**: principio candidato
- **Razón dada**: ninguna

### C-131

- **Afirmación**: Queda abierto el diseño del ancla a un resultado ejecutado, y qué motor de grafo (JP se inclina por Postgres; sin cerrar).
- **Cita**: «- El diseño del ancla a un resultado ejecutado.» — `docs/spec/mecanismos/anillos.md:49`
  - También: «- Qué motor de grafo. JP se inclina por Postgres: para varios proyectos permite Supabase con» — `docs/spec/mecanismos/anillos.md:46`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-27
- **Tipo**: pregunta abierta
- **Razón dada**: ninguna

### C-132

- **Afirmación**: El anillo 0b incluye modelos como declaración, persistencia, codec e identidad y hash como propiedad del nodo; el anillo 1 incluye validar contra el modelo, reglas, detección de mutaciones, anclas, procedencia y política, bitácora y deshacer.
- **Cita**: «modelos como declaración, persistencia, codec, identidad y hash como propiedad del nodo» — `docs/spec/mecanismos/anillos.md:18`
  - También: «validar contra el modelo, reglas, máquina de estados, detección de mutaciones, anclas (a texto, a código y a un resultado ejecutado), procedencia y política, bitácora y deshacer» — `docs/spec/mecanismos/anillos.md:19`
- **Quién lo dice**: documento (autor sin nombre); reparto confirmado por JP 2026-11-27
- **Fecha**: 2026-11-27
- **Tipo**: decisión
- **Razón dada**: ninguna

### C-133

- **Afirmación**: Todavía no se pasa el kernel de kimun a sldb; lo que se hace es refactorizar sldb, y el spec es el de sldb refactorizado, en su código y formatos de hoy.
- **Cita**: «Todavía no se está pasando el kernel de kimun a sldb. Lo que se hace ahora es refactorizar sldb, que hoy está desordenado.» — `docs/spec/decisiones/el-kernel-sigue-la-logica-de-kimun.md:8-9`
- **Quién lo dice**: dueño (2026-11-26, sección «Alcance (JP, 2026-11-26)»)
- **Fecha**: 2026-11-26
- **Tipo**: decisión
- **Razón dada**: ninguna

### C-134

- **Afirmación**: Todo lo que viene después va a envolver a kimun; por eso la lógica de kernel de este spec tiene que ser la misma lógica de kimun.
- **Cita**: «Todo lo que viene después va a envolver a kimun. Por eso la lógica de kernel que se escriba en este spec tiene que ser la misma lógica de kimun.» — `docs/spec/decisiones/el-kernel-sigue-la-logica-de-kimun.md:17-18`
- **Quién lo dice**: dueño (2026-11-26)
- **Fecha**: 2026-11-26
- **Tipo**: decisión
- **Razón dada**: «Por eso la lógica de kernel que se escriba en este spec tiene que ser la misma lógica de kimun.» — `docs/spec/decisiones/el-kernel-sigue-la-logica-de-kimun.md:17-18`

### C-135

- **Afirmación**: kimun es solo nodos y relaciones; los nodos son de tres clases (anclaje, significado, proyección) y las relaciones se tipan (herencia, transclusión, hook y las demás).
- **Cita**: «kimun es solo nodos y relaciones. Los nodos son de tres clases: de anclaje, de significado y de proyección.» — `docs/spec/decisiones/el-kernel-sigue-la-logica-de-kimun.md:19-20`
- **Quién lo dice**: dueño (2026-11-26)
- **Fecha**: 2026-11-26
- **Tipo**: principio candidato
- **Razón dada**: ninguna

### C-136

- **Afirmación**: Un enlace del texto es una relación más.
- **Cita**: «Un enlace del texto es una relación más.» — `docs/spec/decisiones/el-kernel-sigue-la-logica-de-kimun.md:21`
- **Quién lo dice**: dueño (2026-11-26)
- **Fecha**: 2026-11-26
- **Tipo**: principio candidato
- **Razón dada**: ninguna

### C-137

- **Afirmación**: Los modelos de documento son consecuencia y no principio, al revés que en sldb hoy.
- **Cita**: «Los modelos de documento son consecuencia y no principio, al revés que en sldb hoy.» — `docs/spec/decisiones/el-kernel-sigue-la-logica-de-kimun.md:22`
- **Quién lo dice**: dueño (2026-11-26)
- **Fecha**: 2026-11-26
- **Tipo**: principio candidato
- **Razón dada**: «Es una relajación que aprovecha que todo es Clojure: un Lisp es AST puro.» — `docs/spec/decisiones/el-kernel-sigue-la-logica-de-kimun.md:22-23`

### C-138

- **Afirmación**: El store es una clase de grafos, nada más; kimun, por ser Lisp, es homoicónico; precisado después: «al final es todo clojure nomas».
- **Cita**: «**El store es una clase de grafos**, nada más.» — `docs/spec/decisiones/el-kernel-sigue-la-logica-de-kimun.md:27`
- **Quién lo dice**: dueño (2026-11-26)
- **Fecha**: 2026-11-26
- **Tipo**: principio candidato
- **Razón dada**: ninguna

### C-139

- **Afirmación**: Falta definir la persistencia; JP la nombra como el gran problema abierto.
- **Cita**: «**Falta definir la persistencia.** JP lo nombra como el gran problema abierto.» — `docs/spec/decisiones/el-kernel-sigue-la-logica-de-kimun.md:30`
- **Quién lo dice**: dueño (2026-11-26)
- **Fecha**: 2026-11-26
- **Tipo**: pregunta abierta
- **Razón dada**: ninguna

### C-140

- **Afirmación**: El modelo no es un objeto del spec; un documento nunca entra crudo, siempre como AST, y los nodos tienen propiedades, que también son relaciones.
- **Cita**: «**El modelo no es un objeto del spec.** Un documento nunca entra crudo, siempre como AST.» — `docs/spec/decisiones/el-kernel-sigue-la-logica-de-kimun.md:31`
- **Quién lo dice**: dueño (2026-11-26)
- **Fecha**: 2026-11-26
- **Tipo**: principio candidato
- **Razón dada**: ninguna

### C-141

- **Afirmación**: Un nodo puede llevar un hash como propiedad (para un árbol de Merkle), un anclaje de referencia a un blob de git, y otras propiedades.
- **Cita**: «Además un nodo puede llevar un hash como propiedad (para un árbol de Merkle), un anclaje de referencia a un blob de git, y otras.» — `docs/spec/decisiones/el-kernel-sigue-la-logica-de-kimun.md:33-34`
- **Quién lo dice**: dueño (2026-11-26)
- **Fecha**: 2026-11-26
- **Tipo**: principio candidato
- **Razón dada**: ninguna

### C-142

- **Afirmación**: A un nodo se le pueden meter cosas adentro y esas cosas también pueden tener relaciones; eso es lo importante del modelo.
- **Cita**: «**A un nodo se le pueden meter cosas adentro**, y esas cosas también pueden tener relaciones. Eso es lo importante del modelo.» — `docs/spec/decisiones/el-kernel-sigue-la-logica-de-kimun.md:42-43`
- **Quién lo dice**: dueño (2026-11-26, «Tres correcciones de JP»)
- **Fecha**: 2026-11-26
- **Tipo**: principio candidato
- **Razón dada**: ninguna

### C-143

- **Afirmación**: Los objetos y estructuras de datos de sldb no desaparecen: se absorben; las páginas de objeto se conservan y cada una dice cómo se expresa ese objeto en nodos, contenido y relaciones.
- **Cita**: «**Los objetos y estructuras de datos de sldb no desaparecen: se absorben.**» — `docs/spec/decisiones/el-kernel-sigue-la-logica-de-kimun.md:44`
- **Quién lo dice**: dueño (2026-11-26)
- **Fecha**: 2026-11-26
- **Tipo**: decisión
- **Razón dada**: ninguna

### C-144

- **Afirmación**: La implementación de kimun puede no estar haciendo esto; donde no lo haga se corrige; el spec describe la lógica, no el estado del código de kimun.
- **Cita**: «**La implementación de kimun puede no estar haciendo esto.** Donde no lo haga, se corrige más adelante. Este spec describe la lógica, no el estado del código de kimun.» — `docs/spec/decisiones/el-kernel-sigue-la-logica-de-kimun.md:40-41`
- **Quién lo dice**: dueño (2026-11-26)
- **Fecha**: 2026-11-26
- **Tipo**: decisión
- **Razón dada**: ninguna

### C-145

- **Afirmación**: Un documento se identifica por un id propio que nace al marcarlo y no cambia; la ruta es su anclaje; `Modelo:nombre` se conserva porque está escrito en las fuentes.
- **Cita**: «| nodo-documento | Qué lo identifica: nombre o ruta | Un id propio que nace al marcarlo y no cambia; la ruta es su anclaje.» — `docs/spec/decisiones/el-kernel-sigue-la-logica-de-kimun.md:56`
- **Quién lo dice**: dueño (identidad no es hash ni lugar; sin fecha propia en la tabla, página del 2026-11-26) y concilio (id opaco: inferencia registrada en kimun)
- **Fecha**: 2026-11-26
- **Tipo**: principio candidato
- **Razón dada**: ninguna

### C-146

- **Afirmación**: Entre declaración e índice manda la declaración; lo reconstruible no tiene autoridad.
- **Cita**: «| arista-links-to, nodo-store | Declaración contra índice | Manda la declaración; lo reconstruible no tiene autoridad | dueño (núcleo 6.3) |» — `docs/spec/decisiones/el-kernel-sigue-la-logica-de-kimun.md:69`
- **Quién lo dice**: dueño (núcleo 6.3 de kimun; sin fecha propia, página del 2026-11-26)
- **Fecha**: 2026-11-26
- **Tipo**: principio candidato
- **Razón dada**: ninguna

### C-147

- **Afirmación**: Un ancla es un vínculo verificable entre un conocimiento y su soporte; no es identidad.
- **Cita**: «| nodo-ancla | Nodo o arista con huella | Vínculo verificable entre un conocimiento y su soporte; no es identidad | dueño (núcleo 2.3) |» — `docs/spec/decisiones/el-kernel-sigue-la-logica-de-kimun.md:61`
- **Quién lo dice**: dueño (núcleo 2.3 de kimun; sin fecha propia)
- **Fecha**: 2026-11-26
- **Tipo**: principio candidato
- **Razón dada**: ninguna

### C-148

- **Afirmación**: La reconexión de un ancla al renombrar el destino no es automática: el sensor propone y la continuidad se declara; la pérdida no se oculta.
- **Cita**: «| nodo-ancla | Reconexión al renombrar el destino | No es automática: el sensor propone y la continuidad se declara. La pérdida no se oculta | dueño (núcleo 2.4), concilio |» — `docs/spec/decisiones/el-kernel-sigue-la-logica-de-kimun.md:63`
- **Quién lo dice**: dueño (núcleo 2.4 de kimun) y concilio (inferencia registrada en kimun)
- **Fecha**: 2026-11-26
- **Tipo**: principio candidato
- **Razón dada**: ninguna

### C-149

- **Afirmación**: Una sección que el modelo no declara no es error ni ruido: queda en el archivo y no entra al grafo; si importa, se especializa la clase.
- **Cita**: «| nodo-seccion | Crear una sección que el modelo no declara | No es error ni ruido: queda en el archivo y no entra al grafo.» — `docs/spec/decisiones/el-kernel-sigue-la-logica-de-kimun.md:60`
- **Quién lo dice**: dueño (14 §18.2, §18.4 de kimun)
- **Fecha**: 2026-11-26
- **Tipo**: principio candidato
- **Razón dada**: ninguna

### C-150

- **Afirmación**: Las aristas estructurales son proyecciones derivadas del modelo al leer y no se escriben; borrar una es cambiar la fuente.
- **Cita**: «| arista-estructural, arista-contains-y-composes | Aristas o proyecciones | Proyecciones derivadas del modelo al leer; no se escriben. Borrar una es cambiar la fuente | borrador |» — `docs/spec/decisiones/el-kernel-sigue-la-logica-de-kimun.md:67`
- **Quién lo dice**: borrador de kimun («elección del borrador de kimun como núcleo de sldb, sin confirmar»)
- **Fecha**: 2026-11-26
- **Tipo**: principio candidato
- **Razón dada**: ninguna

### C-151

- **Afirmación**: Los padres semánticos y las equivalencias se guardan en el store versionado, como relaciones; es curaduría explícita.
- **Cita**: «| arista-semantic-parent, arista-semantic-equivalent | Dónde se guardan | En el store versionado, como relaciones; es curaduría explícita | dueño (núcleo 3.2) |» — `docs/spec/decisiones/el-kernel-sigue-la-logica-de-kimun.md:70`
- **Quién lo dice**: dueño (núcleo 3.2 de kimun)
- **Fecha**: 2026-11-26
- **Tipo**: principio candidato
- **Razón dada**: ninguna

### C-152

- **Afirmación**: kimun separa el modelo de lectura del de generación y la ida y vuelta idéntica deja de ser obligación; sldb usa hoy una plantilla para las dos direcciones.
- **Cita**: «kimun separa el modelo de lectura del de generación y la ida y vuelta idéntica deja de ser obligación (14 §18.7, dueño).» — `docs/spec/decisiones/el-kernel-sigue-la-logica-de-kimun.md:92-93`
  - También: «sldb usa hoy una plantilla para las dos direcciones.» — `docs/spec/decisiones/el-kernel-sigue-la-logica-de-kimun.md:93`
- **Quién lo dice**: dueño (14 §18.7 de kimun)
- **Fecha**: 2026-11-26
- **Tipo**: principio candidato
- **Razón dada**: ninguna

### C-153

- **Afirmación**: kimun no contesta todo lo que es escribir la fuente (crear sobre un archivo que existe, parche por campo o documento entero, escribir el Python de un modelo).
- **Cita**: «- Todo lo que es escribir la fuente (crear sobre un archivo que existe, parche por campo o» — `docs/spec/decisiones/el-kernel-sigue-la-logica-de-kimun.md:82`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-26
- **Tipo**: pregunta abierta
- **Razón dada**: ninguna

### C-154

- **Afirmación**: Anclar es fundamentar una afirmación en su fuente; un anclaje une lo que se afirma con el lugar exacto que lo respalda y guarda lo que vio de esa fuente.
- **Cita**: «**Anclar es fundamentar una afirmación en su fuente**: «esto lo digo porque está dicho allá».» — `docs/architecture/anchoring.md:9`
  - También: «de esa fuente. Por eso detecta mutaciones: cuando la fuente cambia, lo guardado y lo actual» — `docs/architecture/anchoring.md:11`
- **Quién lo dice**: documento («Documento de autoridad de sldb»; las secciones 3 y 4 atribuyen reglas al dueño)
- **Fecha**: 2026-11-06 (git; las reglas del dueño son del 2026-10-19/20)
- **Tipo**: principio candidato
- **Razón dada**: ninguna

### C-155

- **Afirmación**: Un anclaje que solo resuelve sin guardar lo que vio no verifica nada: dice dónde está su fuente pero no si sigue diciendo lo mismo; un alias (AnchorDoc de pron) resuelve y no fundamenta.
- **Cita**: «Un anclaje que solo resuelve (encuentra a qué apunta) sin guardar lo que vio no verifica nada» — `docs/architecture/anchoring.md:14`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-06 (git)
- **Tipo**: principio candidato
- **Razón dada**: ninguna

### C-156

- **Afirmación**: Docstring y cuerpo son nodos distintos: el anclaje guarda un fingerprint de cada uno (texto normalizado del nodo, no hash del archivo).
- **Cita**: «1. **Docstring y cuerpo son nodos distintos.**» — `docs/architecture/anchoring.md:36`
- **Quién lo dice**: dueño (2026-10-19)
- **Fecha**: 2026-10-19
- **Tipo**: decisión
- **Razón dada**: ninguna

### C-157

- **Afirmación**: `changed` no es un error sino una alerta: la fuente se movió respecto de lo anclado, el estado es válido pero hay que mirarlo.
- **Cita**: «2. **`changed` no es un error, es una alerta**» — `docs/architecture/anchoring.md:40`
- **Quién lo dice**: dueño (2026-10-19)
- **Fecha**: 2026-10-19
- **Tipo**: decisión
- **Razón dada**: ninguna

### C-158

- **Afirmación**: Una referencia rota se intenta reconectar buscando dónde quedó el símbolo; el resultado es «reconnected» o «lost», ambos alertas explícitas.
- **Cita**: «3. **Una referencia rota se intenta reconectar.**» — `docs/architecture/anchoring.md:42`
- **Quién lo dice**: dueño (2026-10-19)
- **Fecha**: 2026-10-19
- **Tipo**: decisión
- **Razón dada**: ninguna

### C-159

- **Afirmación**: Un error es algo roto o que viola un contrato; una alerta es que la fuente se movió respecto de lo registrado.
- **Cita**: «- Un **error** es algo roto o que viola un contrato:» — `docs/architecture/anchoring.md:50`
  - También: «- Una **alerta** es que la fuente se movió respecto de lo registrado:» — `docs/architecture/anchoring.md:52`
- **Quién lo dice**: dueño (2026-10-19, «decisión del dueño» en el título de la sección 4)
- **Fecha**: 2026-10-19
- **Tipo**: principio candidato
- **Razón dada**: ninguna

### C-160

- **Afirmación**: Una alerta jamás es silenciosa: aparece en el texto, en `warnings` del envelope, como annotation en CI y en el resumen final; no hace fallar el comando.
- **Cita**: «- Una alerta **jamás es silenciosa**.» — `docs/architecture/anchoring.md:58`
- **Quién lo dice**: dueño (2026-10-19)
- **Fecha**: 2026-10-19
- **Tipo**: principio candidato
- **Razón dada**: ninguna

### C-161

- **Afirmación**: sldb tiene su propio modelo de anclaje (ref, fingerprint por nodo, estado, provenance); el AnchorDoc de pron sigue siendo un alias de léxico y no se toca.
- **Cita**: «1. **sldb tiene su propio modelo de anclaje.**» — `docs/architecture/anchoring.md:69`
- **Quién lo dice**: dueño (2026-10-20)
- **Fecha**: 2026-10-20
- **Tipo**: decisión
- **Razón dada**: ninguna

### C-162

- **Afirmación**: En `lint` una ruta citada que ya no existe es la alerta `lost`; el ruido estructural (headings que el modelo no declara) sigue siendo error en `lint` y en `stores check`.
- **Cita**: «2. **En `lint`, una ruta citada que ya no existe es la alerta `lost`**» — `docs/architecture/anchoring.md:72`
  - También: «**sigue siendo error**,» — `docs/architecture/anchoring.md:73`
- **Quién lo dice**: dueño (2026-10-20)
- **Fecha**: 2026-10-20
- **Tipo**: decisión
- **Razón dada**: ninguna

### C-163

- **Afirmación**: `anchors check` solo lee; `anchors check --record` es el único que escribe y registra las reconexiones.
- **Cita**: «3. **`anchors check` solo lee.**» — `docs/architecture/anchoring.md:75`
- **Quién lo dice**: dueño (2026-10-20)
- **Fecha**: 2026-10-20
- **Tipo**: decisión
- **Razón dada**: ninguna

### C-164

- **Afirmación**: Un ancla a un documento es el valor de un campo, `doc:Model:name`, o pinneada con `@sha256:<hash>` donde el hash es el hash de contrato del destino que el ancla vio; se persiste en el propio documento.
- **Cita**: «Un ancla a un documento es el **valor de un campo**: `doc:Model:name`, o pinneada,» — `docs/architecture/anchoring.md:84`
  - También: «Un valor ya pinneado no se repinnea: el hash es lo que el ancla vio.» — `docs/architecture/anchoring.md:113-114`
- **Quién lo dice**: documento (autor sin nombre) (GO07)
- **Fecha**: 2026-11-06 (git)
- **Tipo**: mecanismo
- **Razón dada**: ninguna

### C-165

- **Afirmación**: El estado `anchor_state` se calcula al leer y nunca se escribe al shard: editar el destino no invalida al contenedor.
- **Cita**: «La entrada se calcula al leer y **nunca se escribe al shard**» — `docs/architecture/anchoring.md:137-138`
- **Quién lo dice**: documento (autor sin nombre) (GO07)
- **Fecha**: 2026-11-06 (git)
- **Tipo**: mecanismo
- **Razón dada**: ninguna

### C-166

- **Afirmación**: Principio del dueño: la forma de un valor de ancla es una invariante de un documento y la validan los validadores pydantic; lo que depende de otro documento no es validación sino pinneado y `anchors check`.
- **Cita**: «**Validación (principio del dueño).** La forma de un valor es una invariante de un documento:» — `docs/architecture/anchoring.md:101`
  - También: «- **Principio del dueño (2026-11-05).** Las invariantes de **un** documento son validadores» — `docs/architecture/bootstrap-model-set.md:32`
  - También: «Las invariantes de un documento son del modelo; las que dependen del store, de la escritura.» — `docs/architecture/rules.md:36`
- **Quién lo dice**: documento (autor sin nombre); atribuye el principio al dueño sin fecha (bootstrap-model-set.md lo fecha 2026-11-05)
- **Fecha**: 2026-11-06 (git)
- **Tipo**: principio candidato
- **Razón dada**: ninguna

### C-167

- **Afirmación**: Una referencia de código se resuelve por nombre, nunca por línea.
- **Cita**: «- Se resuelve por nombre, nunca por línea: las líneas se mueven sin que nada cambie.» — `docs/architecture/code-anchoring.md:25`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-10-20 (estado: implementado)
- **Tipo**: mecanismo
- **Razón dada**: «las líneas se mueven sin que nada cambie.» — `docs/architecture/code-anchoring.md:25`

### C-168

- **Afirmación**: Formato no es mutación: reindentar, partir líneas o mover comillas no cambia ningún fingerprint; un comentario tampoco.
- **Cita**: «- **Formato no es mutación.** Reindentar, partir líneas o mover comillas no cambia ningún fingerprint.» — `docs/architecture/code-anchoring.md:59-60`
  - También: «El fingerprint es `sha256` del texto normalizado del nodo, no del archivo.» — `docs/architecture/code-anchoring.md:51`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-10-20
- **Tipo**: mecanismo
- **Razón dada**: ninguna

### C-169

- **Afirmación**: El `history` de un anclaje registra lo que pasó con la referencia y nunca se borra.
- **Cita**: «history: # lo que pasó con la referencia, nunca se borra» — `docs/architecture/code-anchoring.md:42`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-10-20
- **Tipo**: mecanismo
- **Razón dada**: ninguna

### C-170

- **Afirmación**: AnchorDoc es un modelo de pron (alias de léxico) que sldb hereda y resuelve; lo que quiera verificar remite al modelo de anclaje de sldb.
- **Cita**: «AnchorDoc es un modelo de **pron** (`pron.models:AnchorDoc`), un alias de léxico que sldb hereda y resuelve» — `docs/architecture/code-anchoring.md:118-119`
- **Quién lo dice**: dueño (2026-10-20, «decisión del dueño 1»)
- **Fecha**: 2026-10-20
- **Tipo**: decisión
- **Razón dada**: ninguna

### C-171

- **Afirmación**: Cada documento declara quién lo escribió, con qué autoridad y con qué operación, en el frontmatter bajo la clave reservada `sldb` (by, at, via, authority, from).
- **Cita**: «Tres cosas, en el frontmatter de cada documento, bajo una sola clave reservada `sldb`:» — `docs/architecture/provenance.md:13`
- **Quién lo dice**: documento (autor sin nombre); «el dueño pidió implementarlo entero» (2026-10-20)
- **Fecha**: 2026-10-20
- **Tipo**: mecanismo
- **Razón dada**: «la heurística de errores y reparaciones de sldb es demasiado estricta porque» — `docs/architecture/provenance.md:4`

### C-172

- **Afirmación**: Si el bloque `sldb` no está, se asume `by: agent`, `at: 0`, `authority: generated`.
- **Cita**: «(regla del dueño)» — `docs/architecture/provenance.md:29-30`
- **Quién lo dice**: dueño (2026-10-20, regla citada)
- **Fecha**: 2026-10-20
- **Tipo**: decisión
- **Razón dada**: «lo menos autoritativo posible, hasta que alguien lo firme.» — `docs/architecture/provenance.md:31`

### C-173

- **Afirmación**: Cinco niveles de autoridad (source_raw, authored, theorem, generated, cache); un cambio en `source_raw` es error porque la fuente no muta y otra versión es otro documento.
- **Cita**: «| `source_raw` | material de afuera: un correo pegado, una transcripción, una spec recibida | un humano, una vez | **error**: la fuente no muta; otra versión es otro documento |» — `docs/architecture/provenance.md:42`
  - También: «Pendiente del dueño: confirmar la forma 2 de la sección 4, los cinco niveles y sus nombres, y» — `docs/architecture/provenance.md:180`
- **Quién lo dice**: documento (autor sin nombre); los nombres source_raw y theorem «son los del dueño»; pendiente del dueño confirmarlos
- **Fecha**: 2026-10-20
- **Tipo**: principio candidato
- **Razón dada**: ninguna

### C-174

- **Afirmación**: El pasado de un documento es su historia en git, y el bloque `sldb` de cada versión dice quién la escribió.
- **Cita**: «No se inventa la rueda: el pasado de un documento es su historia en git, y el bloque `sldb`» — `docs/architecture/provenance.md:60`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-10-20
- **Tipo**: decisión
- **Razón dada**: ninguna

### C-175

- **Afirmación**: La identidad de git no se usa para `by`: el autor está en el documento, no en el commit.
- **Cita**: «El autor está en el documento, no en el commit.» — `docs/architecture/provenance.md:70`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-10-20
- **Tipo**: decisión
- **Razón dada**: «en este repo los commits locales salen» — `docs/architecture/provenance.md:69`

### C-176

- **Afirmación**: El bloque de procedencia mueve `source_hash` (como cualquier escritura) y no mueve `content_hash`: un sello es un cambio de texto, no de datos.
- **Cita**: «un sello es un cambio de texto, no de datos.» — `docs/architecture/provenance.md:103`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-10-20
- **Tipo**: mecanismo
- **Razón dada**: ninguna

### C-177

- **Afirmación**: Se sella solo cuando algo cambió: si el texto sin bloque es igual al de disco, el bloque anterior se conserva.
- **Cita**: «**Se sella solo cuando algo cambió**» — `docs/architecture/provenance.md:110`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-10-20
- **Tipo**: mecanismo
- **Razón dada**: «Esto evita que un generador mueva `at` en cada corrida» — `docs/architecture/provenance.md:111-112`

### C-178

- **Afirmación**: `diagnose_store` sigue produciendo hechos; la capa que los interpreta consulta, en orden, el bloque del documento, el `__authority__` del modelo y la política del store.
- **Cita**: «La capa que los interpreta deja de ser fija y pasa a consultar, en orden: el bloque del documento, el `__authority__` del modelo, y la política del store:» — `docs/architecture/provenance.md:119-120`
  - También: «`diagnose_store` sigue produciendo hechos (`source_hash`, `content_hash`, contrato, roster).» — `docs/architecture/provenance.md:118`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-10-20
- **Tipo**: decisión
- **Razón dada**: «la heurística de errores y reparaciones de sldb es demasiado estricta porque» — `docs/architecture/provenance.md:4`

### C-179

- **Afirmación**: Por defecto es error solo lo roto (archivo ausente, modelo que no importa, store declarado sin construir, enlace a nada, mutación de datos en documento `source_raw` o `generated` declarado); todo movimiento de fuente es alerta.
- **Cita**: «- **error** solo lo roto: archivo trackeado ausente, modelo que no importa, store declarado» — `docs/architecture/provenance.md:138`
  - También: «- **alerta** todo movimiento de fuente: contrato movido, raíz o roster atrasados,» — `docs/architecture/provenance.md:143`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-10-20
- **Tipo**: decisión
- **Razón dada**: ninguna

### C-180

- **Afirmación**: sldb evalúa reglas declaradas y los consumidores las escriben como documentos (RuleDoc).
- **Cita**: «sldb evalúa reglas declaradas; los consumidores las escriben como documentos.» — `docs/architecture/rules.md:4-5`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-06 (estado: implementado, nodos GO06 y GO08)
- **Tipo**: principio candidato
- **Razón dada**: ninguna

### C-181

- **Afirmación**: Nada del resultado de una regla se persiste; el hash de una regla es el `content_hash` de su documento.
- **Cita**: «Nada del resultado de una regla se persiste.» — `docs/architecture/rules.md:32`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-06
- **Tipo**: mecanismo
- **Razón dada**: ninguna

### C-182

- **Afirmación**: La caché de reglas nunca es autoridad: borrarla da los mismos findings.
- **Cita**: «- La caché nunca es autoridad: borrarla da los mismos findings.» — `docs/architecture/rules.md:244`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-06
- **Tipo**: principio candidato
- **Razón dada**: ninguna

### C-183

- **Afirmación**: Un `RelationDoc` declara una arista autorada; si es una transición, su efecto sobre el sujeto viaja en `attributes` y sldb lo resuelve y lo aplica sin persistir.
- **Cita**: «arista autorada; cuando la» — `docs/architecture/edges.md:4`
  - También: «arista es una transición, su efecto sobre el sujeto viaja con ella en `attributes`, y sldb lo» — `docs/architecture/edges.md:5`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-06 (estado: contrato e implementación GO09)
- **Tipo**: mecanismo
- **Razón dada**: ninguna

### C-184

- **Afirmación**: Dentro de un store el lenguaje de predicados es bivaluado y de mundo cerrado: lo que no está en el store no existe; el evaluador no inventa hechos ni persiste resultados.
- **Cita**: «Dentro de un store, el lenguaje es bivaluado y de mundo cerrado: lo que no está en el store no existe.» — `docs/architecture/rules-language.md:190-191`
  - También: «El evaluador no inventa hechos ni persiste resultados.» — `docs/architecture/rules-language.md:192`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-07
- **Tipo**: mecanismo
- **Razón dada**: ninguna

### C-185

- **Afirmación**: El tercer valor `incomplete` se retiró del lenguaje de predicados: toda evaluación que lo habría devuelto devuelve `false`.
- **Cita**: «**Retirado: `incomplete`.**» — `docs/architecture/rules-language.md:204`
  - También: «Toda evaluación» — `docs/architecture/rules-language.md:211`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-07
- **Tipo**: hecho de implementación
- **Razón dada**: «`incomplete` (Kleene fuerte), para una referencia a un store enlazado no disponible. Ningún» — `docs/architecture/rules-language.md:205`

### C-186

- **Afirmación**: El backend de grafo nunca expone su grafo interno; no hay accesor público ni fuga del `MultiDiGraph` de networkx.
- **Cita**: «El backend **nunca expone su grafo interno**.» — `docs/architecture/graph-backend.md:34`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-05/06 (estado: contrato GO03/GO04)
- **Tipo**: mecanismo
- **Razón dada**: ninguna

### C-187

- **Afirmación**: `apply_batch` aplica una lista de cambios en una transacción tras prevalidarlos todos; `POST /save` delega en ella, lo que volvió atómica la ruta de lote.
- **Cita**: «`sldb.api.apply_batch(store, changes)` applies a list of changes» — `docs/architecture/transactions.md:4`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-20 (git)
- **Tipo**: mecanismo
- **Razón dada**: ninguna

### C-188

- **Afirmación**: Un fallo durante el rollback no se traga: `RollbackError` lista las rutas que no se restauraron.
- **Cita**: «- **A failure during the rollback is not swallowed.**» — `docs/architecture/transactions.md:65`
  - También: «- **A file moved without a snapshot is not silently left behind.**» — `docs/architecture/transactions.md:57`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-20 (git)
- **Tipo**: mecanismo
- **Razón dada**: ninguna

### C-189

- **Afirmación**: No hay punto de extensión en Python para vistas (decisión DA1): un hecho que sldb no deriva es un documento que el consumidor escribe en el store, enlazado al documento del que trata.
- **Cita**: «There is no extension point in Python (decision DA1): no view provider, no `computed` field.» — `docs/architecture/views.md:10`
  - También: «A fact sldb does not derive (the result of a build, a review that happened outside) is a» — `docs/architecture/views.md:11`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-19 (git)
- **Tipo**: decisión
- **Razón dada**: ninguna

### C-190

- **Afirmación**: El proyecto solo configura dónde viven sus documentos, qué archivos son nodos y qué campos declaran referencias; sldb lee el resto del índice de aristas y de los archivos; la configuración es dato plano en `store.yaml`.
- **Cita**: «The project only configures *where* its documents live, *which* files are nodes and *which* fields,» — `docs/architecture/project-graph.md:4-5`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-06 (git)
- **Tipo**: mecanismo
- **Razón dada**: ninguna

### C-191

- **Afirmación**: `.sldb/store.yaml` es la parte del store que es fuente: de ella `stores build` reconstruye los índices derivados.
- **Cita**: «`.sldb/store.yaml` is the part of a store that is source:» — `docs/architecture/store-declaration.md:3`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-20 (git)
- **Tipo**: mecanismo
- **Razón dada**: ninguna

### C-192

- **Afirmación**: El nombre de un store enlazado es su identidad; la ruta es dónde estaba su repositorio al registrar el enlace y pertenece a cada máquina.
- **Cita**: «The **name** is the linked store's identity:» — `docs/architecture/store-declaration.md:13`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-20 (git)
- **Tipo**: mecanismo
- **Razón dada**: ninguna

### C-193

- **Afirmación**: SLDB posee la verdad semántica de los documentos Markdown trackeados; el grafo debe ingerirla por el contrato de export versionado y no raspando `.sldb/runtime`.
- **Cita**: «SLDB owns the semantic truth for tracked Markdown documents.» — `docs/architecture/semantic-export-boundary.md:5`
  - También: «KGDB should ingest that truth through the versioned semantic export contract instead of scraping `.sldb/runtime` files directly.» — `docs/architecture/semantic-export-boundary.md:5`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-10-19 (git; nota del 2026-10-18)
- **Tipo**: principio candidato
- **Razón dada**: ninguna

### C-194

- **Afirmación**: El nombre y la versión del contrato `sldb_kgdb_semantic_export` están congelados junto con los ids `sldb://...`.
- **Cita**: «renaming a data contract breaks every reader of files already written.» — `docs/architecture/semantic-export-boundary.md:19`
  - También: «both are frozen, with the `sldb://...` node ids:» — `docs/architecture/semantic-export-boundary.md:19`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-10-19
- **Tipo**: decisión
- **Razón dada**: ninguna

### C-195

- **Afirmación**: S (surface), M (meaning) y G (graph) son todos derivados: no se guardan, se reconstruyen desde el store; `store > model > document > field` es la única capa material.
- **Cita**: «`S`, `M` and `G` are all derived. They are not stored: they are rebuilt from the store» — `docs/architecture/smg-ir.md:21`
  - También: «cache, no on-disk projection). So `store > model > document > field` is the sole material» — `docs/architecture/smg-ir.md:58`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-09-29 (git)
- **Tipo**: principio candidato
- **Razón dada**: ninguna

### C-196

- **Afirmación**: Cada offset del documento es exacto por construcción porque se captura durante el render de la plantilla, sin re-parsear.
- **Cita**: «Every offset is exact by construction because it is captured during the template render phase via sentinel instrumentation (`SpanRecorder`).» — `docs/architecture/segments-and-transclusion.md:5`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-06 (git)
- **Tipo**: mecanismo
- **Razón dada**: ninguna

### C-197

- **Afirmación**: `sldb mcp` lee y escribe un store solo por `sldb.api` y no sabe nada del dominio de specIR; un consumidor monta sus herramientas de dominio encima.
- **Cita**: «reads and writes a store only through `sldb.api`.» — `docs/architecture/mcp.md:6`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-18 (git)
- **Tipo**: mecanismo
- **Razón dada**: «because it knows nothing of specIR's domain: it» — `docs/architecture/mcp.md:5`

### C-198

- **Afirmación**: El nivel de permiso es del operador (`--level`), nunca un argumento de herramienta, y los niveles son acumulativos; los modelos como código Python (nivel 3) nunca se sirven.
- **Cita**: «The level is the operator's (`--level`), never a tool argument, and levels are cumulative.» — `docs/architecture/mcp.md:15`
  - También: «Models as Python code (level 3) are never served: no tool writes a Python module.» — `docs/architecture/mcp.md:23`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-18 (git)
- **Tipo**: mecanismo
- **Razón dada**: ninguna

### C-199

- **Afirmación**: sldb centraliza el vocabulario visual, las paletas y las 8 notaciones builtin absorbidos de spec2viz.
- **Cita**: «La absorción en `sldb` (iniciada en el nodo SV01 del plan `absorber-spec2viz-y-modelos-ui`) centraliza en `sldb` el vocabulario visual, las paletas, las 8 notaciones builtin» — `docs/architecture/notations-and-views.md:9`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-26 (git)
- **Tipo**: hecho de implementación
- **Razón dada**: «Esta separación causaba una dependencia circular y obligatoria hacia `spec2viz` en el ecosistema» — `docs/architecture/notations-and-views.md:7`

### C-200

- **Afirmación**: Una notación puede declarar qué estándar implementa con el campo opcional `standard: {name, version}`.
- **Cita**: «**Estándar implementado (`standard`).** Una notación puede declarar qué estándar implementa» — `docs/architecture/notations-and-views.md:25`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-26 (git)
- **Tipo**: hecho de implementación
- **Razón dada**: «Los tags semánticos no sirven: son de clase de modelo (`__semantics__`), no de cada documento» — `docs/architecture/notations-and-views.md:25`

### C-201

- **Afirmación**: La federación de modelos (el modelo tiene un dueño y los demás lo heredan) figura como propuesta sin implementar.
- **Cita**: «Estado: propuesta (2026-10-17), sin implementar.» — `docs/architecture/model-federation-on-the-graph.md:3`
  - También: «### 1. El modelo tiene un dueño, y los demás lo heredan» — `docs/architecture/model-federation-on-the-graph.md:36`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-10-17
- **Tipo**: hecho de implementación
- **Razón dada**: ninguna

### C-202

- **Afirmación**: Un modelo se define una vez; cada store trackea sus documentos y opera por su cuenta aunque el dueño del modelo no esté o se haya movido.
- **Cita**: «- Cada store opera por su cuenta aunque el central no esté o se haya movido.» — `docs/architecture/model-federation-on-the-graph.md:16`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-10-17
- **Tipo**: principio candidato
- **Razón dada**: «Eso es lo que le da autonomía.» — `docs/architecture/model-federation-on-the-graph.md:53`

### C-203

- **Afirmación**: Borrador: extraer `store/` a un store genérico que no sabe qué es un documento, cómo se serializa ni de qué dominio es; sldb sería su primer cliente.
- **Cita**: «Estado: draft. Propone extraer `sldb/src/sldb/store/` a un **store genérico**» — `docs/architecture/store-extraction-proposal.md:5`
  - También: «Regla: el core no menciona formato ni dominio en ninguna firma pública.» — `docs/architecture/store-extraction-proposal.md:52`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-10-18 (traído desde graph_ui)
- **Tipo**: decisión
- **Razón dada**: ninguna

### C-204

- **Afirmación**: El retiro de la capa `runtime/edges/` está cancelado; la capa se queda.
- **Cita**: «> **Estado (2026-10-18): retiro cancelado.** La capa `runtime/edges/` se queda.» — `docs/architecture/edges-retirement-plan.md:3`
  - También: «Decisión del mantenedor (documentada, no discutida): la capa» — `docs/architecture/edges-retirement-plan.md:12`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-10-18
- **Tipo**: decisión
- **Razón dada**: «recibió funcionalidad que el snapshot no tiene» — `docs/architecture/edges-retirement-plan.md:4`

### C-205

- **Afirmación**: La rama `refactor-target` (reescritura de sldb en Rust y luego como kernel Clojure/Babashka) se archivó como otra dirección de producto en otro lenguaje; main es el paquete Python.
- **Cita**: «Another product direction in another language; main is the Python package» — `docs/architecture/archived-branches.md:14`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-10-18
- **Tipo**: decisión
- **Razón dada**: ninguna

### C-206

- **Afirmación**: Principio del dueño: las invariantes de un documento son validadores pydantic del modelo; las que relacionan varios documentos son `RuleDoc`.
- **Cita**: «- **Principio del dueño (2026-11-05).** Las invariantes de **un** documento son validadores» — `docs/architecture/bootstrap-model-set.md:32`
  - También: «pydantic del modelo; las que relacionan **varios** documentos son `RuleDoc`» — `docs/architecture/bootstrap-model-set.md:33`
- **Quién lo dice**: dueño (2026-11-05)
- **Fecha**: 2026-11-07 (documento)
- **Tipo**: principio candidato
- **Razón dada**: ninguna

### C-207

- **Afirmación**: El estado de un ancla (`anchor_state`) es de lectura, nunca un campo escrito.
- **Cita**: «estado es de lectura (`anchor_state`), nunca un campo escrito.» — `docs/architecture/bootstrap-model-set.md:158`
- **Quién lo dice**: documento (autor sin nombre); recomendación del redactor, «Decisión del dueño: PENDIENTE»
- **Fecha**: 2026-11-07
- **Tipo**: principio candidato
- **Razón dada**: ninguna

### C-208

- **Afirmación**: El documento recomienda un set de siete modelos bootstrap pero no decide: cada punto termina con «Decisión del dueño: PENDIENTE».
- **Cita**: «Decisión del dueño: PENDIENTE (adoptado / rechazado)» — `docs/architecture/bootstrap-model-set.md:117`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-07
- **Tipo**: pregunta abierta
- **Razón dada**: ninguna

### C-209

- **Afirmación**: La jerarquía de modelos de evidencia (herencia o `__family__`) compara y recomienda pero no decide; la decisión del dueño está pendiente.
- **Cita**: «PENDIENTE: decide el dueño» — `docs/architecture/evidence-model-family.md:437`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-11-07
- **Tipo**: pregunta abierta
- **Razón dada**: ninguna

### C-210

- **Afirmación**: Propuesta: mantener SLDB como infraestructura Markdown/store y mover el comportamiento operacional de flujo a deskops.
- **Cita**: «This note captures a useful next architectural step: keep SLDB as the structured Markdown/store infrastructure, and move richer operational workflow behavior into the downstream `deskops` layer.» — `docs/architecture/deskops-boundary-proposal.md:3`
  - También: «- stores and integrity hashing» — `docs/architecture/deskops-boundary-proposal.md:19`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-10-17 (git)
- **Tipo**: decisión
- **Razón dada**: ninguna

### C-211

- **Afirmación**: Lo que existe ahora, según este documento: una biblioteca Python para flujos reversibles Markdown <-> Pydantic, con subsistema de store.
- **Cita**: «- A Python library for reversible Markdown <-> Pydantic model workflows» — `docs/architecture/current-system-overview.md:9`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-09-13 (verificado ese día)
- **Tipo**: hecho de implementación
- **Razón dada**: ninguna

### C-212

- **Afirmación**: La extracción desde código puede emitir hechos de relación sin convertirse en un segundo almacén de grafo; las relaciones persistidas son de la capa de grafo de sldb, y no van `edges` ni grafos en el frontmatter de docstring.
- **Cita**: «Source extraction can emit relationship facts without becoming a second graph store.» — `docs/architecture/code-docstring-indexing.spec.md:21`
  - También: «Consumers filter these semantic tags instead of inferring format from a folder, filename, or model name.» — `docs/architecture/code-docstring-indexing.spec.md:23`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-10-18 (estado: implemented)
- **Tipo**: principio candidato
- **Razón dada**: ninguna

### C-213

- **Afirmación**: El paquete externo `kgdb` ya no existe: se fusionó en sldb.
- **Cita**: «Nota 2026-10-18: el paquete externo `kgdb` ya no existe (fusionado en sldb» — `docs/architecture/superseded-code-audit.md:7`
- **Quién lo dice**: documento (autor sin nombre)
- **Fecha**: 2026-10-18 (nota sobre una auditoría de 2026-09-24)
- **Tipo**: hecho de implementación
- **Razón dada**: ninguna

## Contradicciones vistas

### X-01 El journal por hash: vigente en un ADR aceptado, retirado en otros documentos

sldb-absorbs-kgdb (Accepted, 2026-09-20) establece un journal por store encadenado por hash y una verificación de cadena en `stores check`; journal-authority (2026-11-04) lo retira por decisión del dueño del 2026-10-29, `layers.toml` dice «la cadena por hash retirada», y provenance.md (2026-10-20) todavía lo describe como «congelado». El ADR aceptado nunca fue enmendado en este punto.

- «Every write that goes through `sldb.api` is recorded by SLDB, in a per-store journal chained by hash.» — `docs/architecture/sldb-absorbs-kgdb.md:66`
- «`sldb` grows a write journal, and `stores check` gains a chain verification.» — `docs/architecture/sldb-absorbs-kgdb.md:99`
- «el journal no tiene función y se retira: ninguna escritura lo produce,» — `docs/architecture/journal-authority.md:5-6`
- «la cadena por hash retirada» — `contracts/layers.toml:320`
- «El journal sigue congelado y no gana ningún escritor; se retira cuando `docs history` exista.» — `docs/architecture/provenance.md:73-74`

### X-02 El deshacer: «por sesión y en memoria» frente al registro de lotes

pron-is-archived (2026-11-25) dice que el deshacer del MCP es por sesión y en memoria y que un registro persistente entre sesiones pasa a SLDB; journal-authority §4 (2026-11-26) ya describe `undo_batches` que funciona entre procesos. La lista de lo que falta en el ADR parece desfasada un día.

- «SLDB's MCP undo is per session and in memory.» — `docs/architecture/pron-is-archived.md:36-37`
- «`undo_changes` del MCP, desde cualquier proceso sobre el mismo store.» — `docs/architecture/journal-authority.md:74`

### X-03 Lo que se describe como existente y otro documento dice archivado o retirado

El AGENTS del workspace declara `pron/` archivado (2026-11-25) y `spec2viz/` retirado; sin embargo derived-store-boundary lista ambos entre «los cinco stores de SLDB_1» y hace que el CI de sldb construya el store de pron para heredar tres modelos; code-docstring-indexing.spec (estado «implemented») sigue nombrando a «Pron graph queries and spec2viz projections»; anchoring.md y code-anchoring.md siguen apoyándose en el `AnchorDoc` de pron; identity.toml cuenta a spec2viz entre quienes usan funciones de `cli/`. El ADR sldb-absorbs-kgdb conserva la sección «pron is a semantic shell», que pron-is-archived declara reemplazada.

- «and `spec2viz/` (retired; it continues as specIR)» — `/home/jp/proyectos/SLDB_1/AGENTS.md:5`
- «`pron` is archived; do not add uses of it.» — `/home/jp/proyectos/SLDB_1/AGENTS.md:14`
- «Los cinco stores de SLDB_1 (deskops, sldb, spec2viz, pron, scion) se migran con este» — `docs/architecture/derived-store-boundary.md:100`
- «el store de pron y sldb los hereda por `../pron/.sldb` (106ed3c0).» — `docs/architecture/derived-store-boundary.md:110`
- «| Persisted structural and reviewed semantic relationships | sldb graph layer | Pron graph queries and spec2viz projections |» — `docs/architecture/code-docstring-indexing.spec.md:18`
- «Seis funciones de `cli/` usadas por código de producción de deskops y spec2viz:» — `contracts/identity.toml:370`
- «- Supersedes: the section "pron is a semantic shell" of [SLDB Absorbs KGDB](sldb-absorbs-kgdb.md)» — `docs/architecture/pron-is-archived.md:6`

### X-04 `sldb serve`: «no existe en la interfaz» frente a documentado y medido

identity.toml (git 2026-11-25) lista `TASK-sldb-serve.md` con el estado «el comando se documenta en docs/ y no existe en la interfaz»; el README documenta `sldb serve` y el ADR one-command (2026-11-25) lo mide con unas 30 rutas. (duda del extractor: la entrada de identity.toml puede ser anterior y no haberse actualizado.)

- «sin cierre; el comando se documenta en docs/ y no existe en la interfaz» — `contracts/identity.toml:221`
- «| `sldb serve` | about 30 routes, 45 files, 2,510 lines | hand-written on `http.server`; no extensions, no undo |» — `docs/architecture/one-command-taxonomy-served-by-fastmcp.md:16`
- «`sldb serve` exposes the store over HTTP so that UIs never touch Markdown directly» — `README.md:217`

### X-05 Notaciones: dónde viven y qué falta

notations-and-views.md y `layers.toml` describen las 8 notaciones builtin como absorbidas por sldb; el ADR aceptado del 2026-11-25 las manda a specIR (no ejecutado) y dice que sldb todavía debe la pieza «una notación declara qué estándar implementa», que notations-and-views ya documenta como campo `standard`.

- «centraliza en `sldb` el vocabulario visual, las paletas, las 8 notaciones builtin» — `docs/architecture/notations-and-views.md:9`
- «notaciones, glifos, enlaces, paletas y vistas como modelos y catálogos builtin; absorbido de spec2viz (SV01)» — `contracts/layers.toml:548`
- «- The builtin notations and `diagram_specs` move out of SLDB.» — `docs/architecture/mechanism-in-sldb-content-in-specir.md:32`
- «SLDB still owes three pieces of mechanism: a notation declaring which standard it implements,» — `docs/architecture/mechanism-in-sldb-content-in-specir.md:37`
- «**Estándar implementado (`standard`).** Una notación puede declarar qué estándar implementa» — `docs/architecture/notations-and-views.md:25`

### X-06 Modelos: un nodo por nombre frente a modelos calificados por store

El README y model-federation describen un nodo de modelo por nombre, compartido por todos los stores; el ADR en Draft one-address (puntos 4 y 5 confirmados por el dueño el 2026-11-26) los califica por el store dueño y dice que revierte esa regla. Además model-federation figura «propuesta … sin implementar» mientras el README documenta la herencia como implementada.

- «The graph has one node per model name (`sldb://model/TaskDoc` is the same node in every store)» — `README.md:529-530`
- «This reverts the "one vocabulary across stores" rule for models» — `docs/architecture/one-address-grammar-two-spaces.md:65-66`
- «Estado: propuesta (2026-10-17), sin implementar.» — `docs/architecture/model-federation-on-the-graph.md:3`
- «a model is defined once, in the store that owns it, and inherited by the others (below).» — `README.md:465-466`

### X-07 Qué identifica a un documento: tres respuestas

El spec de decisiones (JP, 2026-11-26) dice «un id propio que nace al marcarlo y no cambia; la ruta es su anclaje»; el ADR en Draft one-address dice que la dirección estructural, la posición en el árbol de contención, «is its identity»; las reglas y aristas usan hoy `Model:name`; store-declaration dice que el nombre es la identidad de un store enlazado.

- «Un id propio que nace al marcarlo y no cambia; la ruta es su anclaje.» — `docs/spec/decisiones/el-kernel-sigue-la-logica-de-kimun.md:56`
- «One thing has one structural address and one address names one thing. It is its identity.» — `docs/architecture/one-address-grammar-two-spaces.md:41-42`
- «`DOC` es `Model:name`, `store:Model:name` (un store enlazado) o una ruta» — `docs/architecture/rules.md:68`
- «The same structural address is written four ways, and none covers everything:» — `docs/architecture/one-address-grammar-two-spaces.md:19`

### X-08 Reversibilidad: obligación en los contratos, relajada en la decisión de JP

identity.toml, layers.toml, el ADR de surface y el README exigen o presentan la ida y vuelta Markdown–estructura; la decisión de JP del 2026-11-26 (citando kimun 14 §18.7) dice que la ida y vuelta idéntica deja de ser obligación.

- «direccionables, consultables, anclados a su origen y reversibles a su superficie.» — `contracts/identity.toml:13`
- «árbol a texto reversible; sin esto la representación es un volcado, no un lugar donde trabajar» — `contracts/layers.toml:225`
- «exact round trip over character offsets.» — `docs/architecture/surface-is-an-editor-contract.md:50`
- «kimun separa el modelo de lectura del de generación y la ida y vuelta idéntica deja de ser obligación (14 §18.7, dueño).» — `docs/spec/decisiones/el-kernel-sigue-la-logica-de-kimun.md:92-93`

### X-09 El modelo: principio o consecuencia

La decisión de JP dice que los modelos son consecuencia y no principio, «al revés que en sldb hoy»; `layers.toml`, el README y standards.md tratan al modelo pydantic como la base («el sistema entero está hecho de modelos validados», «the single source of truth for schema and semantics», «Pydantic-First Boundaries»).

- «Los modelos de documento son consecuencia y no principio, al revés que en sldb hoy.» — `docs/spec/decisiones/el-kernel-sigue-la-logica-de-kimun.md:22`
- «sistema entero está hecho de modelos validados» — `contracts/layers.toml:193`
- «the Pydantic class is the single source of truth for schema and semantics.» — `README.md:546`
- «**Pydantic-First Boundaries:** All inter-module data transfers must use Pydantic» — `standards.md:25`

### X-10 Secciones que el modelo no declara: error frente a «ni error ni ruido»

anchoring.md (dueño, 2026-10-20) mantiene el ruido estructural como error y provenance.md lo permite en modelos narrativos; la decisión del 2026-11-26 (JP, citando kimun 14 §18.2 y §18.4) dice que una sección no declarada «no es error ni ruido».

- «**sigue siendo error**,» — `docs/architecture/anchoring.md:73`
- «- **allow** el ruido estructural en modelos narrativos (su template no declara ningún heading» — `docs/architecture/provenance.md:145`
- «| nodo-seccion | Crear una sección que el modelo no declara | No es error ni ruido: queda en el archivo y no entra al grafo.» — `docs/spec/decisiones/el-kernel-sigue-la-logica-de-kimun.md:60`

### X-11 Reconexión de anclas: automática con alerta frente a «no es automática»

anchoring.md y code-anchoring.md (dueño, 2026-10-19/20) reconectan un símbolo movido cuando hay un único candidato y lo reportan como alerta `reconnected`; la tabla del 2026-11-26 dice (núcleo 2.4 de kimun) que la reconexión «no es automática: el sensor propone y la continuidad se declara». anchoring.md añade que para documentos no hay `reconnected`.

- «3. **Una referencia rota se intenta reconectar.**» — `docs/architecture/anchoring.md:42`
- «| `reconnected(X → Y)` | el nombre ya no existe y hay **un único** candidato (sección 5) | alerta | se reporta y se registra en `history`; puede venir con `changed` |» — `docs/architecture/code-anchoring.md:74`
- «| nodo-ancla | Reconexión al renombrar el destino | No es automática: el sensor propone y la continuidad se declara.» — `docs/spec/decisiones/el-kernel-sigue-la-logica-de-kimun.md:63`
- «**No hay `reconnected`** para documentos» — `docs/architecture/anchoring.md:126`

### X-12 ¿Congelado o activo? Y descripciones fechadas

identity.toml resuelve que el congelamiento «no ocurrió» y el README abre con «Active», pero el cuerpo del README sigue hablando de «this frozen checkout» y de documentación verificada el 2026-09-13. current-system-overview describe sldb como «biblioteca Python para flujos reversibles Markdown <-> Pydantic», justo la redacción que identity.toml dice haber superado.

- «tratarlo como una tensión abierta: no ocurrió.» — `contracts/identity.toml:173`
- «The former v0.6 removal target was a historical plan, not a confirmed release commitment for this frozen checkout.» — `README.md:120`
- «Documentation checked against the working tree on 2026-09-13» — `README.md:14`
- «- A Python library for reversible Markdown <-> Pydantic model workflows» — `docs/architecture/current-system-overview.md:9`

### X-13 Conteos: ejes y unidades

El README dice «24 axes, five viable units»; `layers.toml` declara 32 tablas `[[axis]]` y 7 tablas `[[unit]]` (incluye `notacion`, que su propio comentario llama «No son unidades»); `unit_gap` lista solo cinco unidades. `layers.toml` habla de «los cinco ejes de identidad» pero marca `identity = true` en seis ejes (conteo propio del extractor).

- «The capability map — 24 axes, five viable units, and which of them can be» — `README.md:25`
- «missing_in = ["nucleo", "persistencia", "grafo", "adaptadores", "recuperacion"]» — `contracts/layers.toml:733`
- «id = "notacion"» — `contracts/layers.toml:683`
- «Los cinco ejes de identidad forman un nudo de 11 aristas internas.» — `contracts/layers.toml:595`

### X-14 Reglas de tamaño: 100 líneas o 80

standards.md fija 100 líneas por archivo; `layers.toml` describe las reglas mecanizadas de `tests/test_clean_code_rules.py` como «ochenta por archivo».

- «**The 100-Line Rule:** No file should exceed 100 lines of code» — `standards.md:15`
- «una clase por archivo, diez líneas por función, ochenta por archivo» — `contracts/layers.toml:749-750`

### X-15 «Sin legado» frente a superficies legacy y shims

standards.md prohíbe código legado y carpetas «compat»; el README documenta `sldb legacy ...` como superficie vigente y alias singulares deprecados, y sldb-absorbs-kgdb conservó un paquete `kgdb` como shim «not deleted on this change».

- «**No Legacy Code / Zero Noise:** The system does not tolerate legacy code or "compat" folders.» — `standards.md:7`
- «lives under `sldb legacy ls|get|glob|find`» — `README.md:83`
- «compatibility shim that re-exports from `sldb`, and is not deleted on this change.» — `docs/architecture/sldb-absorbs-kgdb.md:35`

### X-16 ¿Quién posee la verdad semántica?

El README sitúa a sldb como capa de renderizado y navegación sobre la semántica canónica de `specYaml` y dice que no debe competir con él; semantic-export-boundary dice que sldb posee la verdad semántica de los documentos trackeados.

- «but it should not compete with `specyaml/` as the semantic source-of-truth contract.» — `README.md:29`
- «SLDB owns the semantic truth for tracked Markdown documents.» — `docs/architecture/semantic-export-boundary.md:5`

### X-17 Un retiro cancelado dentro del mismo documento

edges-retirement-plan abre con «retiro cancelado» pero su cuerpo sigue dando la decisión del mantenedor de retirar la capa `runtime/edges/`.

- «> **Estado (2026-10-18): retiro cancelado.** La capa `runtime/edges/` se queda.» — `docs/architecture/edges-retirement-plan.md:3`
- «Decisión del mantenedor (documentada, no discutida): la capa» — `docs/architecture/edges-retirement-plan.md:12`

### X-18 Estado de provenance.md

El encabezado dice que solo la etapa 1 está hecha; la sección 6 marca las etapas 1 a 4 como «Hecha»; y el cierre dice que sigue pendiente la confirmación del dueño de la forma 2, los cinco niveles y sus nombres.

- «la etapa 1 (sección 6) está hecha y» — `docs/architecture/provenance.md:3`
- «4. **Hecha.** La política de la sección 5 y la salida de error/alerta:» — `docs/architecture/provenance.md:170`
- «Pendiente del dueño: confirmar la forma 2 de la sección 4, los cinco niveles y sus nombres, y» — `docs/architecture/provenance.md:180`

### X-19 Cuántos niveles tiene el árbol de hashes, y si es cadena o árbol

El README habla de «three-level YAML index cascade», de «four hashes form a Merkle chain» y de «The hash chain is a Merkle tree»; AGENTS.md habla de «los dos niveles»; los ADR viejos usan los nombres deprecados `hash_a`..`hash_d`/`hash_c`. La decisión de JP lista el árbol de Merkle bajo «Abierto» en anillos.md.

- «The store maintains a three-level YAML index cascade:» — `README.md:373`
- «The four hashes form a Merkle chain.» — `README.md:393`
- «todos los hashes de los dos niveles desde los shards de `.sldb/core/documents/` y el contrato» — `AGENTS.md:25`
- «keyed by the same `hash_c`.» — `docs/architecture/sldb-absorbs-kgdb.md:53`
- «El árbol es el árbol de Merkle de los hashes: la forma barata de detectar mutaciones (JP).» — `docs/spec/mecanismos/anillos.md:48`

### X-20 El kernel de Clojure: archivado como «otra dirección de producto» y a la vez base lógica

archived-branches (2026-10-18) archiva la reescritura Clojure/Babashka como «Another product direction in another language; main is the Python package»; la decisión de JP del 2026-11-26 dice que todo lo que viene después va a envolver a kimun (Clojure). (duda del extractor: no son el mismo kernel, pero el documento archivado no lo aclara.)

- «Another product direction in another language; main is the Python package» — `docs/architecture/archived-branches.md:14`
- «Todo lo que viene después va a envolver a kimun.» — `docs/spec/decisiones/el-kernel-sigue-la-logica-de-kimun.md:17`

### X-21 Clasificación interna de identity.toml

identity.toml clasifica `contracts` como directorio de autoaplicación («Contenido, no código») aunque `layers.toml` e `identity.toml` son los contratos que gobiernan el producto; y su lista de paquetes del producto no incluye `links`, que `layers.toml` pone en la capa 2. (duda del extractor.)

- «directories = [".sldb", "knowledge", "desk", "ledger", "runs", "contracts"]» — `contracts/identity.toml:99`
- «packages = ["core", "runtime", "store", "api", "selfdoc", "models", "cli", "code", "notations", "mcp"]» — `contracts/identity.toml:48`
- «packages = ["store", "links"]» — `contracts/layers.toml:34`

### X-22 El ADR aceptado se enmienda a sí mismo

sldb-absorbs-kgdb dice en el cuerpo que el grafo no usa networkx y que el análisis queda fuera; su enmienda del mismo día revierte ambas cláusulas. Quien lea solo el cuerpo (Status: Accepted) obtiene la regla vieja.

- «that the current implementation deliberately avoids (no networkx; adjacency maps and iterative BFS» — `docs/architecture/sldb-absorbs-kgdb.md:58`
- «`networkx>=3.0` is a hard dependency: pure Python, no compiled extensions.» — `docs/architecture/sldb-absorbs-kgdb.md:169`

## Lo que no leí

- `contracts/schemas/sldb_document_payload.schema.json`, `contracts/schemas/sldb_kgdb_semantic_export.schema.json`, `contracts/fixtures/sldb_kgdb_semantic_export.v1.json` y `contracts/queries/sldb/`: solo listados, no abiertos. Los nombres vienen de `contracts/integration.contract.yaml`.
- `docs/architecture/architecture.html` y `docs/architecture/spec2viz/` (diagramas): no abiertos. `docs/architecture/` tiene 45 archivos `.md` (no 46) más ese `.html` y ese directorio.
- Leídos solo en cabecera y por búsqueda de palabras clave (obligación, razón, dueño), no de punta a punta: `bootstrap-model-set.md`, `evidence-model-family.md` (recomiendan y dejan «PENDIENTE»; solo extraje el principio del dueño y el estado), `code-docstring-indexing.spec.md` (cabecera, §1 de titularidad), `code-docstring-indexing-handoff.md`, `superseded-code-audit.md` (cabecera y títulos), `edges-retirement-plan.md` (solo banner y primera decisión), `sldb-text-layer-vs-kgdb-graph-layer.md` (estado y racional 1; el cuerpo es de un ADR reemplazado), `store-extraction-proposal.md` (§0 y §1), `what-the-graph-is-not-being-asked.md`, `references.md`, `selectors.md`, `segments-and-transclusion.md`, `model-authoring.md`, `project-graph.md`, `views.md`, `tags.md`, `transactions.md`, `store-declaration.md` (solo el primer tercio de cada uno), `graph-backend.md` (cabecera, §analyze y §eval), `rules.md` y `rules-language.md` (cabecera, semántica y mapa de implementación; no la gramática ni los ejemplos).
- `current-cli-tree.md`, `current-source-tree.md`, `database_component_diagram.md`, `refactored_components.md`, `deskops-boundary-proposal.md`: solo las primeras líneas; son inventarios o diagramas (2026-05 a 2026-09) sin afirmaciones de «qué es» más allá de las ya fichadas.
- `README.md`: leído en las secciones de identidad, almacén, caché, federación y serve (líneas 1-140, 205-222, 360-550); no leí los apartados de comandos (líneas 140-360 y 550 en adelante), que son referencia de uso.
- `standards.md`: leído completo salvo la tabla de cumplimiento histórica.
- `contracts/layers.toml`: leído completo, pero las anotaciones `# medido …` largas de `needs`/`needed_by` solo se vieron truncadas.
- `AGENTS.md` del workspace: el texto estaba en el contexto de la tarea y lo releí con `cat -n`; no tiene fecha en git (el directorio padre no es un repositorio) y uso el mtime.
