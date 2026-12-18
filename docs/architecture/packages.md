# Paquetes sobre sldb: declaración, instalación y descubrimiento

Un paquete consumidor (un plugin) **declara** lo que aporta como dato, sldb lo **instala**
en un store con un comando, y `sldb mcp` lo **descubre** por entry points — sin que sldb
importe al paquete: la dirección es paquete → `sldb.api`. Este es el contrato que
[`cli-extension.md`](cli-extension.md) deja para los verbos y
[`mcp.md`](mcp.md#extension-point) para las tools: aquí se suma la declaración instalable.

## La declaración

Un `PackageDeclaration` (`sldb.stores.packages.package_declaration`), como dict, como
objeto o como archivo YAML/JSON:

```yaml
name: mi_paquete
models: ["mi_paquete.models:ItemDoc"]        # o {ref, canonical}
declared_models:                             # modelos como dato (ModelDeclaration)
  - {name: ItemUiDoc, base: ItemDoc, fields: [{name: screen, type: str, description: "…"}]}
predicates:                                  # tipos de relación, como los declara store.yaml
  owns: {axis: possessive, description: "…"}
include: [{model: ItemDoc, glob: "items/*.md"}]   # o `includes:`; reglas include de store.yaml
tag_namespaces: [{name: kind, hierarchical: false}]  # tags, como los declara store.yaml
tag_models: [ItemDoc]
folders: ["items"]
seeds:                                       # reglas y pantallas viajan como documentos semilla
  - path: items/welcome.md
    document: {model: ItemDoc, name: welcome, payload: {title: Welcome}}
  - path: pantallas/catalogo.md
    document: {model: MiPantallaDoc, name: catalogo, payload: {…composición…}}
notations: ["pkg:mi_paquete/catalogo.yml"]   # se sincronizan tras registrar los modelos
```

Las semillas son las de `store.yaml` (`Seed`): `text`, `file` (incluido `pkg:`) o
`document` — este último se renderiza con el modelo declarado y se trackea. Una regla
es un documento `RuleDoc`; la composición de una pantalla de surface, un documento del
modelo que el paquete registre para ella. Nada de eso es código del instalador: es dato
en el store, editable como cualquier documento. Cuando una semilla trackeada es un
`RuleDoc`, la instalación registra ese modelo por sí misma (como siembra los tipos de
relación builtin), así que las reglas sembradas corren desde la misma llamada, sin un
registro aparte; si el store ya declara `RuleDoc` con otro `model_ref`, es un conflicto.

Un modelo también se declara como dato, sin Python del paquete: `declared_models` lleva un
`ModelDeclaration` por modelo (el mismo de `sldb.api.create_model`: campos, plantilla, `base`).
La instalación genera su módulo en el proyecto del store (`sldb_generated/`, como
`create_model`) antes de construirlo, y lo registra por su `module:Class` como cualquier modelo
del paquete; un `base` que el mismo paquete registra se lee de su referencia, así que un desk
agrega un tipo de tarea que extiende `TaskDoc` declarándolo, y sus semillas se siembran en la
misma instalación. Reinstalar regenera el mismo módulo y lo reporta presente.
`sldb_generated/` es código del proyecto y va en git: `stores build` no lo regenera (solo la
instalación y `models create` lo escriben), y `store.yaml` apunta a sus módulos.

Un modelo que el paquete pasa de clase a `declared_models` se migra al reinstalar: si el store lo
registra con un `model_ref` de los módulos del propio paquete, la instalación lo genera y cambia
su `model_ref` sin tocar sus documentos, y lo reporta en `models_repointed`. Una semilla cuyo
documento el store ya sigue en otra ruta queda en `seeds_conflicts` y no se escribe.

Antes de registrarlo, el módulo generado pasa una ida y vuelta con un payload de ejemplo: un
valor inventado por campo, el default de un campo opcional que el modelo rechaza con ese valor
(un campo heredado que su base valida) y, cuando el modelo entero lo rechaza (un validador entre
campos), la instancia mínima. Lo que una base exige y no se puede inventar (un `status` de su
ciclo de vida) lo da la declaración en `example`: `{status: draft}`.

## La composición de una pantalla, como documento

La pantalla que un paquete quiere que surface abra viaja como un documento más del store (del
modelo que el paquete registre, sembrado con `document`), no como un archivo de la interfaz.
Su payload es el formato que el compositor de surface lee por la API
(`surface/src/core/screen-composition.ts`):

- `categories`: la lista de categorías de la pantalla, cada una `{name, diagrams: [{id, title,
  diagram_type, label?, description?, notes?, tags?, src?}]}` — el índice clicable (con el rótulo
  corto `label` si se declara y las `tags` como badges, filtrables por etiqueta en el índice; el
  ítem seleccionado muestra además su `description`, sus `notes` y los átomos ligados a su spec
  o a su nodo). Un ítem sin spec, solo con `src` (imagen, mmd o puml), surface lo muestra en
  línea y solo para lectura, con el aviso de que no se edita, en vez de montar los editores.
- los paneles, como lista `panels: [{view, binds_to}]` o como campos objeto con esa forma
  (p. ej. `graph_editor`, `text_editor`): `view` nombra una vista de surface que montar tal cual
  (`diagram` = el editor de grafo, `source` = el editor de texto) y `binds_to` dice a qué se
  liga el panel en la pantalla (el diagrama elegido: `selected_diagram`; el documento del nodo
  seleccionado en el grafo: `selected_node`).

Sin categorías con ítems o sin paneles con vista, el documento no es una composición y surface
lo abre como documento común. Nada del formato nombra al paquete que lo siembra: es dato del
store, editable como cualquier documento.

## La instalación

```console
sldb stores install-package mi_paquete --store . --apply            # por entry point
sldb stores install-package mi_paquete.plugin:PLUGIN --store . --apply
sldb stores install-package ./mi-paquete.yaml --store . --apply
```

`sldb.api.install_package(store, declaration, apply=True)` fusiona la declaración completa en
una llamada en `.sldb/store.yaml` — modelos (incluido `RuleDoc` cuando el paquete siembra
reglas) y predicados por nombre, includes y declaraciones de tags por identidad o nombre,
carpetas y semillas por ruta —, guarda, y construye el store (`build_store`: registra los modelos, aplica los includes, trackea lo declarado
y siembra carpetas y semillas), siembra los tipos de relación builtin de sldb
(`init_relations`: `RelationTypeDoc`, `RelationDoc` y sus predicados) y por último
sincroniza las notaciones. Los tipos de relación builtin son de sldb: un paquete no los
declara ni importa `sldb.models.builtin_relation_types`. Un store que no
existe se crea (`init_store`): un store nuevo queda con los modelos y semillas del
paquete usando solo el comando.

El informe (`PackageInstallReport`) dice qué cambió: `models_added/present`,
`predicates_added/present`, `includes_added/present`, `tag_namespaces_added/present`,
`tag_models_added/present`, `seeds_added/updated/present/conflicts`,
`relation_types_seeded`, `notations_synced`, `changed`. Una segunda instalación idéntica no cambia nada y lo
reporta como presente. Una semilla cuya declaración cambió es una **actualización**
(la entrada se reemplaza y se reporta; el modo `managed` reescribe el archivo,
`if_missing` lo conserva). Un modelo que el store ya declara con otro `model_ref`, o
un predicado o tag namespace definido de otro modo, es un conflicto: no se escribe nada.

Sin `--apply`, nada se escribe — ni siquiera un store nuevo — y el informe dice lo que
cambiaría. Salida 1 si una ruta semilla está en conflicto; 2 si la declaración choca
con el store.

## El descubrimiento

La distribución declara el entry point:

```toml
[project.entry-points."sldb.plugins"]
mi_paquete = "mi_paquete.plugin:PLUGIN"
```

`PLUGIN` es un dict o un objeto con estas claves (todas opcionales, al menos una):

- `declaration`: un `PackageDeclaration`, un dict, o un callable que devuelve uno.
  Es lo que se instala por nombre (`stores install-package mi_paquete`).
- `mcp_extension`: `register(server, context)`, la misma forma que
  `sldb mcp --extension module:function`. Un callable pelado cargado del entry point
  cuenta como extensión MCP (su única contribución son tools).

`sldb mcp` descubre las extensiones de los paquetes instalados y las carga sin flag
(`sldb.mcp.extension.discover_extensions`, reexportado en `sldb.api.mcp`); `--extension`
sigue funcionando y una misma extensión pasada por ambas vías corre una vez.
`--no-plugin-discovery` apaga el descubrimiento. Un entry point roto detiene el arranque
nombrándolo, como un `--extension` inexistente.

Los verbos de CLI siguen entrando por `sldb --extension` (ver
[`cli-extension.md`](cli-extension.md)); el descubrimiento de verbos por entry point no
es parte de este contrato todavía.
