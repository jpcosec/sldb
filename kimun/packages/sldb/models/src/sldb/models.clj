(ns sldb.models
  "Compiled Ring 1 declarations from Pydantic StructuredNLDoc models: AnchorDoc, AnnotationDoc, CliCommandDoc, CodeAnchorDoc, EvidenceDoc, GlyphDoc, LinkDoc, NotationDoc, PaletteDoc, PythonSymbolDoc, RelationDoc, RelationTypeDoc, RuleDoc, SpecDoc, SpecNodeDoc, SubscriptionDoc, SurfaceDoc, ViewDoc."
  {:iri "urn:kimun:pkg:sldb:models:" :vocab vocab.rdf :how :declared :by "sldb-compiler"}
  (:require [vocab.rdf :as rdf]
            [vocab.rdfs :as rdfs]
            [vocab.sh :as sh]))

;; Domain relations derived from model fields
(relation has-template "Original StructuredNLDoc __template__ string attached to class A." {:kind :property})
(relation semantic-facet "Compiled semantic facet token attached to class A." {:kind :property})
(relation annotation "W3C Web Annotation (TextQuoteSelector and FragmentSelector RFC 5147) of the selection; null when recorded by ref." {:kind :property})
(relation architecture "Authored architectural role or boundary." {:kind :datatype})
(relation architecture-spec "Explicit architecture-spec reference and hash." {:kind :datatype})
(relation arguments "Markdown argument reference; selfdoc emits fenced JSON retaining argparse defaults, cardinality, choices, actions, and exclusive groups." {:kind :datatype})
(relation atom-refs "`atoms:` del elemento, como ids `AtomDoc:<atom id>`." {:kind :object})
(relation attributes "Free attributes of this edge (a multiplicity, a role, a transition's action); copied to the index edge's metadata as `attributes`. A transition's `sets` (field -> scalar or list of scalars written on the subject) and `terminal` (boolean) follow the convention of docs/architecture/edges.md." {:kind :property})
(relation axis "Predicate axis this relation answers (WHAT, WHY, HOW, WHERE, WHEN, PROVENANCE, ...); registered as an sldb predicate so prose links share the vocabulary." {:kind :datatype})
(relation backgrounds "Fondo de cada tema: `{light, dark}` en `#rrggbb`." {:kind :property})
(relation body "The annotation text, Markdown." {:kind :datatype})
(relation cardinality "How many targets one source may have and how many sources one target may have; validated at ingest." {:kind :datatype})
(relation category "Categoria del catalogo (`category` de vistas.yml); graph_ui agrupa los specs por ella." {:kind :datatype})
(relation claim "What is being said because of this symbol: the statement the anchor grounds." {:kind :datatype})
(relation collection "Coleccion del spec de la que sale el elemento (nodes, artifacts, states, steps, participants, classes, components, stages)." {:kind :datatype})
(relation color "Color de la linea: token de la paleta, `#rrggbb` o `{light, dark}`; ausente = el de la superficie." {:kind :property})
(relation colors "Tokens de color: nombre -> `{light, dark}`." {:kind :property})
(relation command-path "Full command path as invoked, space-separated (e.g. 'stores init')." {:kind :datatype})
(relation commands "Newline list of leaf command names in this surface." {:kind :datatype})
(relation compartments "Campos del payload que se muestran como compartimentos, en orden (`data.attributes`)." {:kind :datatype})
(relation condition "sldb --where predicate for this edge only; empty inherits the type's condition." {:kind :datatype})
(relation contains "Ids `SpecNodeDoc:<spec>.<elemento>` de los elementos anidados (`contains:` del spec)." {:kind :object})
(relation created "ISO 8601 moment of creation." {:kind :datatype})
(relation creator "Who wrote the annotation." {:kind :datatype})
(relation data "Claves de `data:` del spec que no son elementos ni aristas (p. ej. `data.entity` de un spec de estados); se conservan tal como las declara el spec." {:kind :property})
(relation description "Texto libre." {:kind :datatype})
(relation diagram-type "Tipo de diagrama al que aplica (class, state, component...)." {:kind :datatype})
(relation direction "Directed edges read source->target only; undirected edges are materialized in both directions." {:kind :datatype})
(relation docstring "Declared source docstring, when applicable." {:kind :datatype})
(relation draw "Como se dibuja: `line`, `nest`, `lane`, `cell` o `axis`." {:kind :datatype})
(relation element "Id del elemento dentro del spec." {:kind :datatype})
(relation encodings "Ejes campo->propiedad visual: `{field, property: shape|fill|stroke|stroke_style, map: {valor: token}}`; se aplican sobre el glifo base (glifo explicito > encoding > paleta)." {:kind :property})
(relation ended-at "When the recorded run ended; empty while it has not ended." {:kind :datatype})
(relation ends "Extremos de una relacion reificada: nombre -> {relation, label, terminal}." {:kind :property})
(relation event-types "Event types taken, as action names (`create`, `update`, `delete`, `move`, `write`) or full `sldb.document.<action>` types; empty means every type." {:kind :datatype})
(relation fill "Relleno: token de la paleta, `#rrggbb` (el mismo en los dos temas) o `{light, dark}`." {:kind :property})
(relation form "Forma pron equivalente al par model/where, si alguien la interpreta; spec2viz no." {:kind :datatype})
(relation function "Papel semantico del glifo en la notacion (class, interface, state, terminal)." {:kind :datatype})
(relation glyphs "Ids `GlyphDoc:<notation>.<glyph>` en orden de prioridad: el primero que casa gana." {:kind :object})
(relation head-commit "Git commit (7 to 40 lowercase hex) the recorded run ran at; empty when not tied to a commit." {:kind :datatype})
(relation history "What happened to the reference, never erased: `{event: reconnected, from, to, at}`, `{event: recorded, at}`." {:kind :property})
(relation how-it-works "What the command does step by step and how it uses the store/graph." {:kind :datatype})
(relation icon "Icono del set declarado por la paleta (Lucide, kebab-case)." {:kind :datatype})
(relation icon-set "Set de iconos declarado: `{name, version, icons}`; solo esos nombres son validos." {:kind :property})
(relation id "Stable id, conventionally 'anchor-<symbol>'." {:kind :datatype})
(relation imports "JSON import facts for the containing module." {:kind :datatype})
(relation ink "Color del texto en cada tema: `{light, dark}`." {:kind :property})
(relation keyword "Estereotipo o palabra clave encima del rotulo (`«interface»`)." {:kind :datatype})
(relation kind "What class of referent the symbol names: model | doc | relation | operation | projection | expr (a derived relation: an s-expression template with _ holes)." {:kind :datatype})
(relation kinds "Estilo por kind: `{shape, icon, fill, stroke}` con colores como tokens." {:kind :property})
(relation label "Plantilla del rotulo; `{campo}` lee del payload del documento." {:kind :datatype})
(relation label-style "Estilo del rotulo (italic, bold) o vacio." {:kind :datatype})
(relation layout "Layout de la vista: `kind` (graph, tree, lanes, grid, axis) y sus parametros (direction...)." {:kind :property})
(relation level "Nivel que dibuja: `types`, `instances` o `both`." {:kind :datatype})
(relation line "Trazo de la linea: `solid`, `dashed`, `dotted`." {:kind :datatype})
(relation links "Ids `LinkDoc:<notation>.<link>`." {:kind :object})
(relation listener "Opaque identifier of who listens, owned by the consumer (sldb neither knows nor routes to it); empty when nobody in particular." {:kind :datatype})
(relation lost "Whether the symbol is gone from the scanned source; the document is kept and marked lost, not deleted or untracked." {:kind :datatype})
(relation markers "Marcas que apuntan a un elemento sin ser su glifo (el pseudoestado inicial): `id`, `shape`, `model`, `where`." {:kind :property})
(relation message "Optional text the finding starts with, before the explanation of the clause that decided it." {:kind :datatype})
(relation model "Modelo del store cuyos documentos dibuja (SpecNodeDoc, ClassDoc...)." {:kind :datatype})
(relation module "Importable module containing the symbol." {:kind :datatype})
(relation moment "When the rule is evaluated; `sldb rules check` without --subject runs only the on_check rules, and an on_delete rule runs before a document stops being tracked." {:kind :datatype})
(relation motivation "Why the annotation was made (a W3C Web Annotation motivation)." {:kind :datatype})
(relation motive "Natural-language meaning of the symbol: what it refers to and why, legible to humans." {:kind :datatype})
(relation name "Nombre de la notacion, igual al id." {:kind :datatype})
(relation nav "Rotulo corto de navegacion del catalogo (`nav` de vistas.yml)." {:kind :datatype})
(relation nodes "Ids `SpecNodeDoc:<spec>.<elemento>` de los nodos del spec; el indice los convierte en aristas `references`." {:kind :property})
(relation normalization "Version of the fingerprint rules the anchor was recorded under (code-anchoring.md §3)." {:kind :datatype})
(relation notation "Id `NotationDoc:<name>` de la notacion a la que pertenece." {:kind :object})
(relation notes "Optional markdown notes about this specific authored edge." {:kind :datatype})
(relation output-sha256 "SHA-256 (64 lowercase hex) of the output this evidence records; empty when there is no output to hash." {:kind :datatype})
(relation palette "Id `PaletteDoc:<name>` de la paleta que usa; ausente si la notacion no usa estilo." {:kind :object})
(relation params "Parametros de vista compuesta (GD25): `{name, required, default}`, referenciados como `{name}` en el `select` de las secciones." {:kind :property})
(relation projection "Proyeccion del store sobre la que se dibuja; `all` sin filtro." {:kind :datatype})
(relation provenance "Source of this anchor definition (spec section or code path)." {:kind :datatype})
(relation purpose "Why the command exists and what problem it solves." {:kind :datatype})
(relation qualname "Lexical qualified name inside the module." {:kind :datatype})
(relation recorded-with "The scanner that produced `seen`, e.g. `treesitter-symbols/1 (tree-sitter-python 0.25)` for code or `markdown-sections/1 (...)` for text." {:kind :datatype})
(relation ref "Typed referent: model:<Name> | doc:<name> | edge:<rel>[:dir] | op:<fn> | fields:<f1,f2> | view:<name> | expr:(<s-expression with _ holes>)." {:kind :datatype})
(relation refs "`refs:` del elemento: ids `Model:name` (o `store:Model:name`) de documentos que el nodo apunta." {:kind :object})
(relation relation "Nombre de la relacion del store que dibuja (`relation_type` de los RelationDoc)." {:kind :datatype})
(relation relation-type "Id `RelationTypeDoc:reltype-<relation>`; el indice lo convierte en arista hacia el tipo de relacion." {:kind :property})
(relation relations "Nombres de tipos de relacion que se conservan entre esos nodos; vacio = todos." {:kind :datatype})
(relation sections "Secciones ordenadas de vista compuesta (GD25); vacio = vista de proyeccion de grafo (SV02)." {:kind :property})
(relation seen "One fingerprint per node as recorded: signature, shape, docstring (null when none) and body." {:kind :property})
(relation selection "The selection this anchor was recorded from, with the exact quote of the span; null when recorded by ref." {:kind :property})
(relation selector-exact "Quoted text of the target the annotation is about (Web Annotation TextQuoteSelector `exact`); empty when none." {:kind :datatype})
(relation selector-field "Name of the target's field the annotation is about; empty when it is about the whole document." {:kind :datatype})
(relation severity "Level of the finding a false condition produces; an error fails `sldb rules check`." {:kind :datatype})
(relation sha256 "SHA-256 del YAML en el momento de la sincronizacion." {:kind :datatype})
(relation shape "Forma primitiva de la superficie (class-box, rounded-box, rounded-container, bullseye...)." {:kind :datatype})
(relation signature "Syntactic callable signature, when applicable." {:kind :datatype})
(relation source-end "Terminal en el origen (none, open-arrow, filled-arrow, hollow-triangle, hollow-diamond, filled-diamond, filled-circle, bar)." {:kind :datatype})
(relation source-id "The source end: an export id Model:name (store:Model:name for a linked store), any structural address inside a document (st/Model/name/field, st/Model/name#section: the edge ends at the document and keeps the path), or file:<path> for a versioned file, which is an endpoint of its own and not a tracked document." {:kind :object})
(relation source-label "Plantilla del rotulo junto al origen (`{from_multiplicity}`), sobre el payload y los `attributes` del RelationDoc." {:kind :datatype})
(relation source-path "Path relative to the scanned root." {:kind :datatype})
(relation source-sha256 "Hash of the containing source file." {:kind :datatype})
(relation source-span "Inclusive one-based source line span." {:kind :datatype})
(relation source-types "Node classes allowed as source: model names (with inheritance) or index node types; empty means any." {:kind :datatype})
(relation spec "Id `SpecDoc:<spec id>` del spec al que pertenece el elemento." {:kind :object})
(relation spec-path "Ruta del YAML relativa a la raiz del proyecto del store." {:kind :datatype})
(relation standard "Estandar que implementa: `name` y `version` opcional; ausente si la notacion no declara ninguno." {:kind :property})
(relation started-at "When the recorded run started, as written by whoever recorded it (empty while unknown)." {:kind :datatype})
(relation status "`open` until someone resolves it." {:kind :datatype})
(relation stroke "Trazo: token de la paleta, `#rrggbb` o `{light, dark}`." {:kind :property})
(relation stroke-style "Estilo del trazo: `solid` (defecto), `dashed` u `open`." {:kind :datatype})
(relation style "`style.kinds` neutral del spec (kind -> fill, stroke, icon): segundo nivel de la precedencia de estilo (glifo > spec > paleta); ausente si el spec no lo declara." {:kind :property})
(relation subject "The document this evidence is about, as `doc:<Model>:<name>`, pinned to its contract hash on save; empty when it proves nothing in particular." {:kind :property})
(relation summary "Resumen del catalogo (`desc` de vistas.yml)." {:kind :datatype})
(relation surface "Surface/command-group name as exposed by the CLI (e.g. stores, docs)." {:kind :datatype})
(relation symbol "The grammar symbol this anchor defines (e.g. user, check, preferences)." {:kind :datatype})
(relation synopsis "One-line help string; the argparse `help=` for this command." {:kind :datatype})
(relation system "System/tool that owns this command (e.g. sldb, deskops)." {:kind :datatype})
(relation tags "Namespaced semantic tags for retrieval and grouping." {:kind :datatype})
(relation target "Export id `Model:name` of the annotated document." {:kind :object})
(relation target-end "Terminal en el destino." {:kind :datatype})
(relation target-id "The target end: an export id Model:name (store:Model:name for a linked store), any structural address inside a document (st/Model/name/field, st/Model/name#section: the edge ends at the document and keeps the path), or file:<path> for a versioned file, which is an endpoint of its own and not a tracked document." {:kind :object})
(relation target-label "Plantilla del rotulo junto al destino (`{to_multiplicity}`)." {:kind :datatype})
(relation target-types "Node classes allowed as target: model names (with inheritance) or index node types; empty means any." {:kind :datatype})
(relation title "Short heading of the annotation, shown as the H1." {:kind :datatype})
(relation usage "Concrete example invocation(s) of the command." {:kind :datatype})
(relation version "Version declarada en el spec." {:kind :datatype})
(relation where "Predicado sobre el payload, en la gramatica de `sldb find --where`; vacio casa con todo." {:kind :datatype})

;; Class hierarchy
(rdf/type sldb.models/AnchorDoc rdfs/Class)
(has-template sldb.models/AnchorDoc "---\nid: ⸢rev•id⸥\nsymbol: ⸢rev•symbol⸥\nkind: ⸢rev•kind⸥\nref: ⸢rev•ref⸥\ntags: ⸢rev•tags⸥\nprovenance: ⸢optrev•provenance⸥\n---\n\n# ⸢render•symbol⸥\n\n## Motive\n\n⸢rev•motive⸥")
(semantic-facet sldb.models/AnchorDoc "type:anchor")
(semantic-facet sldb.models/AnchorDoc "type:knowledge")
(semantic-facet sldb.models/AnchorDoc "workspace:anchors")
(semantic-facet sldb.models/AnchorDoc "workspace:knowledge")
(rdf/type sldb.models/AnnotationDoc rdfs/Class)
(has-template sldb.models/AnnotationDoc "---\ntarget: ⸢rev•target⸥\nselector_field: ⸢rev•selector_field⸥\nselector_exact: ⸢rev•selector_exact⸥\ncreator: ⸢rev•creator⸥\ncreated: ⸢rev•created⸥\nmotivation: ⸢rev•motivation⸥\nstatus: ⸢rev•status⸥\n---\n\n# ⸢rev•title⸥\n\n## Body\n\n⸢rev,markdown•body⸥")
(semantic-facet sldb.models/AnnotationDoc "type:annotation")
(rdf/type sldb.models/CliCommandDoc rdfs/Class)
(has-template sldb.models/CliCommandDoc "---\nid: ⸢rev•id⸥\nsystem: ⸢rev•system⸥\ncommand_path: ⸢rev•command_path⸥\nsynopsis: ⸢rev•synopsis⸥\ntags: ⸢rev•tags⸥\nprovenance: ⸢optrev•provenance⸥\n---\n\n# ⸢render•command_path⸥\n\n## Synopsis\n\n⸢render•synopsis⸥\n\n## Purpose\n\n⸢rev•purpose⸥\n\n## How It Works\n\n⸢rev•how_it_works⸥\n\n## Arguments\n\n⸢rev•arguments⸥\n\n## Usage\n\n⸢rev•usage⸥")
(semantic-facet sldb.models/CliCommandDoc "type:cli_command")
(semantic-facet sldb.models/CliCommandDoc "type:knowledge")
(semantic-facet sldb.models/CliCommandDoc "workspace:commands")
(semantic-facet sldb.models/CliCommandDoc "workspace:knowledge")
(rdf/type sldb.models/CodeAnchorDoc rdfs/Class)
(has-template sldb.models/CodeAnchorDoc "---\nref: ⸢rev•ref⸥\nkind: ⸢rev•kind⸥\nseen: ⸢rev,dict•seen⸥\nnormalization: ⸢rev•normalization⸥\nrecorded_with: ⸢rev•recorded_with⸥\nselection: ⸢optrev,dict•selection⸥\nannotation: ⸢optrev,dict•annotation⸥\nhistory: ⸢optrev,list•history⸥\ntags: ⸢optrev,list•tags⸥\n---\n\n# ⸢render•ref⸥\n\n## Claim\n\n⸢rev•claim⸥")
(semantic-facet sldb.models/CodeAnchorDoc "type:anchor")
(semantic-facet sldb.models/CodeAnchorDoc "type:code")
(semantic-facet sldb.models/CodeAnchorDoc "type:knowledge")
(semantic-facet sldb.models/CodeAnchorDoc "workspace:anchors")
(semantic-facet sldb.models/CodeAnchorDoc "workspace:knowledge")
(rdf/type sldb.models/EvidenceDoc rdfs/Class)
(has-template sldb.models/EvidenceDoc "---\nsubject: ⸢rev•subject⸥\nstarted_at: ⸢rev•started_at⸥\nended_at: ⸢rev•ended_at⸥\noutput_sha256: ⸢rev•output_sha256⸥\nhead_commit: ⸢rev•head_commit⸥\n---\n\n# ⸢rev•title⸥")
(semantic-facet sldb.models/EvidenceDoc "type:evidence")
(rdf/type sldb.models/GlyphDoc rdfs/Class)
(has-template sldb.models/GlyphDoc "---\nid: ⸢rev•id⸥\nnotation: ⸢optrev•notation⸥\nmodel: ⸢rev•model⸥\nwhere: ⸢rev•where⸥\nshape: ⸢rev•shape⸥\nlabel: ⸢rev•label⸥\nlabel_style: ⸢rev•label_style⸥\nkeyword: ⸢rev•keyword⸥\ncompartments: ⸢rev,list•compartments⸥\nfunction: ⸢rev•function⸥\nform: ⸢rev•form⸥\nkind: ⸢optrev•kind⸥\nfill: ⸢optrev•fill⸥\nstroke: ⸢optrev•stroke⸥\nstroke_style: ⸢rev•stroke_style⸥\nicon: ⸢optrev•icon⸥\n---\n\n# ⸢rev•title⸥\n\n## Description\n\n⸢rev,markdown•description⸥")
(semantic-facet sldb.models/GlyphDoc "layer:presentation")
(semantic-facet sldb.models/GlyphDoc "system:spec2viz")
(semantic-facet sldb.models/GlyphDoc "type:glyph")
(semantic-facet sldb.models/GlyphDoc "type:notation")
(rdf/type sldb.models/LinkDoc rdfs/Class)
(has-template sldb.models/LinkDoc "---\nid: ⸢rev•id⸥\nnotation: ⸢optrev•notation⸥\nrelation: ⸢rev•relation⸥\nrelation_type: ⸢rev•relation_type⸥\nmodel: ⸢rev•model⸥\ndraw: ⸢rev•draw⸥\nline: ⸢rev•line⸥\nsource_end: ⸢rev•source_end⸥\ntarget_end: ⸢rev•target_end⸥\nlabel: ⸢rev•label⸥\nsource_label: ⸢optrev•source_label⸥\ntarget_label: ⸢optrev•target_label⸥\nends: ⸢rev•ends⸥\nform: ⸢rev•form⸥\ncolor: ⸢optrev•color⸥\n---\n\n# ⸢rev•title⸥\n\n## Description\n\n⸢rev,markdown•description⸥")
(semantic-facet sldb.models/LinkDoc "layer:presentation")
(semantic-facet sldb.models/LinkDoc "system:spec2viz")
(semantic-facet sldb.models/LinkDoc "type:link")
(semantic-facet sldb.models/LinkDoc "type:notation")
(rdf/type sldb.models/NotationDoc rdfs/Class)
(has-template sldb.models/NotationDoc "---\nid: ⸢rev•id⸥\nname: ⸢rev•name⸥\ndiagram_type: ⸢rev•diagram_type⸥\nlevel: ⸢rev•level⸥\nprojection: ⸢rev•projection⸥\nlayout: ⸢rev•layout⸥\nmarkers: ⸢rev•markers⸥\nencodings: ⸢rev•encodings⸥\nglyphs: ⸢rev,list•glyphs⸥\nlinks: ⸢rev,list•links⸥\npalette: ⸢optrev•palette⸥\nstandard: ⸢optrev•standard⸥\n---\n\n# ⸢rev•title⸥\n\n## Description\n\n⸢rev,markdown•description⸥")
(semantic-facet sldb.models/NotationDoc "layer:presentation")
(semantic-facet sldb.models/NotationDoc "system:spec2viz")
(semantic-facet sldb.models/NotationDoc "type:notation")
(semantic-facet sldb.models/NotationDoc "type:vocabulary")
(rdf/type sldb.models/PaletteDoc rdfs/Class)
(has-template sldb.models/PaletteDoc "---\nid: ⸢rev•id⸥\nname: ⸢rev•name⸥\nbackgrounds: ⸢rev•backgrounds⸥\nink: ⸢rev•ink⸥\nicon_set: ⸢rev•icon_set⸥\ncolors: ⸢rev•colors⸥\nkinds: ⸢rev•kinds⸥\n---\n\n# ⸢rev•title⸥\n\n## Description\n\n⸢rev,markdown•description⸥")
(semantic-facet sldb.models/PaletteDoc "layer:presentation")
(semantic-facet sldb.models/PaletteDoc "system:spec2viz")
(semantic-facet sldb.models/PaletteDoc "type:palette")
(semantic-facet sldb.models/PaletteDoc "type:vocabulary")
(rdf/type sldb.models/PythonSymbolDoc rdfs/Class)
(has-template sldb.models/PythonSymbolDoc "---\nid: ⸢rev•id⸥\nsystem: ⸢rev•system⸥\nmodule: ⸢rev•module⸥\nqualname: ⸢rev•qualname⸥\nkind: ⸢rev•kind⸥\nsource_path: ⸢rev•source_path⸥\nsource_span: ⸢rev•source_span⸥\nsource_sha256: ⸢rev•source_sha256⸥\nlost: ⸢rev•lost⸥\narchitecture_spec: ⸢rev•architecture_spec⸥\ntags: ⸢rev•tags⸥\nprovenance: ⸢rev•provenance⸥\n---\n\n# ⸢render•qualname⸥\n\n## Signature\n\n⸢rev•signature⸥\n\n## Docstring\n\n⸢rev•docstring⸥\n\n## Imports\n\n⸢rev•imports⸥\n\n## Purpose\n\n⸢rev•purpose⸥\n\n## Architecture\n\n⸢rev•architecture⸥")
(semantic-facet sldb.models/PythonSymbolDoc "source:code")
(semantic-facet sldb.models/PythonSymbolDoc "source:python")
(semantic-facet sldb.models/PythonSymbolDoc "type:code_symbol")
(semantic-facet sldb.models/PythonSymbolDoc "type:knowledge")
(semantic-facet sldb.models/PythonSymbolDoc "workspace:knowledge")
(semantic-facet sldb.models/PythonSymbolDoc "workspace:symbols")
(rdf/type sldb.models/RelationDoc rdfs/Class)
(has-template sldb.models/RelationDoc "---\nsource_id: ⸢rev•source_id⸥\ntarget_id: ⸢rev•target_id⸥\nrelation_type: ⸢rev•relation_type⸥\ncondition: ⸢rev•condition⸥\nattributes: ⸢rev,dict•attributes⸥\n---\n\n# ⸢rev•title⸥\n\n## Notes\n\n⸢rev,markdown•notes⸥")
(semantic-facet sldb.models/RelationDoc "layer:topology")
(semantic-facet sldb.models/RelationDoc "type:instance")
(semantic-facet sldb.models/RelationDoc "type:relation")
(rdf/type sldb.models/RelationTypeDoc rdfs/Class)
(has-template sldb.models/RelationTypeDoc "---\nname: ⸢rev•name⸥\ndirection: ⸢rev•direction⸥\ncardinality: ⸢rev•cardinality⸥\naxis: ⸢rev•axis⸥\nsource_types: ⸢rev,list•source_types⸥\ntarget_types: ⸢rev,list•target_types⸥\ncondition: ⸢rev•condition⸥\n---\n\n# ⸢rev•title⸥\n\n## Description\n\n⸢rev,markdown•description⸥")
(semantic-facet sldb.models/RelationTypeDoc "layer:topology")
(semantic-facet sldb.models/RelationTypeDoc "type:relation")
(semantic-facet sldb.models/RelationTypeDoc "type:type")
(rdf/type sldb.models/RuleDoc rdfs/Class)
(has-template sldb.models/RuleDoc "---\nsubject: ⸢rev•subject⸥\nwhere: ⸢rev•where⸥\ncondition: ⸢rev•condition⸥\nseverity: ⸢rev•severity⸥\nmoment: ⸢rev•moment⸥\nmessage: ⸢rev•message⸥\n---\n\n# ⸢rev•title⸥")
(semantic-facet sldb.models/RuleDoc "layer:governance")
(semantic-facet sldb.models/RuleDoc "type:rule")
(rdf/type sldb.models/SpecDoc rdfs/Class)
(has-template sldb.models/SpecDoc "---\nid: ⸢rev•id⸥\ndiagram_type: ⸢rev•diagram_type⸥\nversion: ⸢rev•version⸥\nspec_path: ⸢rev•spec_path⸥\nsha256: ⸢rev•sha256⸥\nnotation: ⸢optrev•notation⸥\ncategory: ⸢optrev•category⸥\nnav: ⸢optrev•nav⸥\nsummary: ⸢optrev•summary⸥\nstyle: ⸢optrev•style⸥\ndata: ⸢optrev•data⸥\nnodes: ⸢rev,list•nodes⸥\n---\n\n# ⸢rev•title⸥\n\n## Description\n\n⸢rev,markdown•description⸥")
(semantic-facet sldb.models/SpecDoc "layer:topology")
(semantic-facet sldb.models/SpecDoc "system:spec2viz")
(semantic-facet sldb.models/SpecDoc "type:architecture")
(semantic-facet sldb.models/SpecDoc "type:spec")
(rdf/type sldb.models/SpecNodeDoc rdfs/Class)
(has-template sldb.models/SpecNodeDoc "---\nid: ⸢rev•id⸥\nspec: ⸢rev•spec⸥\nelement: ⸢rev•element⸥\nkind: ⸢rev•kind⸥\ncollection: ⸢optrev•collection⸥\nrefs: ⸢rev,list•refs⸥\natom_refs: ⸢rev,list•atom_refs⸥\ncontains: ⸢rev,list•contains⸥\ndata: ⸢optrev•data⸥\n---\n\n# ⸢rev•title⸥\n\n## Description\n\n⸢rev,markdown•description⸥")
(semantic-facet sldb.models/SpecNodeDoc "layer:topology")
(semantic-facet sldb.models/SpecNodeDoc "system:spec2viz")
(semantic-facet sldb.models/SpecNodeDoc "type:architecture")
(semantic-facet sldb.models/SpecNodeDoc "type:node")
(semantic-facet sldb.models/SpecNodeDoc "type:spec")
(rdf/type sldb.models/SubscriptionDoc rdfs/Class)
(has-template sldb.models/SubscriptionDoc "---\nname: ⸢rev•name⸥\nmodel: ⸢rev•model⸥\nwhere: ⸢rev•where⸥\nevent_types: ⸢rev,list•event_types⸥\nlistener: ⸢rev•listener⸥\n---\n\n# ⸢rev•title⸥")
(semantic-facet sldb.models/SubscriptionDoc "type:subscription")
(rdf/type sldb.models/SurfaceDoc rdfs/Class)
(has-template sldb.models/SurfaceDoc "---\nid: ⸢rev•id⸥\nsystem: ⸢rev•system⸥\nsurface: ⸢rev•surface⸥\ntags: ⸢rev•tags⸥\nprovenance: ⸢optrev•provenance⸥\n---\n\n# ⸢render•surface⸥\n\n## Purpose\n\n⸢rev•purpose⸥\n\n## How It Works\n\n⸢rev•how_it_works⸥\n\n## Commands\n\n⸢rev•commands⸥")
(semantic-facet sldb.models/SurfaceDoc "type:knowledge")
(semantic-facet sldb.models/SurfaceDoc "type:surface")
(semantic-facet sldb.models/SurfaceDoc "workspace:knowledge")
(semantic-facet sldb.models/SurfaceDoc "workspace:surfaces")
(rdf/type sldb.models/ViewDoc rdfs/Class)
(has-template sldb.models/ViewDoc "---\nid: ⸢rev•id⸥\nname: ⸢rev•name⸥\nnodes: ⸢rev•nodes⸥\nrelations: ⸢rev,list•relations⸥\ndirection: ⸢rev•direction⸥\nnotation: ⸢optrev•notation⸥\nlayout: ⸢rev•layout⸥\nparams: ⸢optrev•params⸥\nsections: ⸢optrev,list•sections⸥\n---\n\n# ⸢rev•title⸥\n\n## Description\n\n⸢rev,markdown•description⸥")
(semantic-facet sldb.models/ViewDoc "layer:presentation")
(semantic-facet sldb.models/ViewDoc "system:spec2viz")
(semantic-facet sldb.models/ViewDoc "type:view")

;; SHACL shapes
(sh/NodeShape sldb.models/AnchorDocShape
  {sh/targetClass sldb.models/AnchorDoc
   sh/property [{sh/path sldb.models/id sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/kind sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/motive sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/provenance sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/ref sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/symbol sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/tags sh/datatype xsd/string}]})
(sh/NodeShape sldb.models/AnnotationDocShape
  {sh/targetClass sldb.models/AnnotationDoc
   sh/property [{sh/path sldb.models/body sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/created sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/creator sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/motivation sh/maxCount 1 sh/datatype xsd/string sh/in ["assessing" "bookmarking" "classifying" "commenting" "describing" "editing" "highlighting" "identifying" "linking" "moderating" "questioning" "replying" "tagging"]}
                {sh/path sldb.models/selector-exact sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/selector-field sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/status sh/maxCount 1 sh/datatype xsd/string sh/in ["open" "resolved"]}
                {sh/path sldb.models/target sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/title sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}]})
(sh/NodeShape sldb.models/CliCommandDocShape
  {sh/targetClass sldb.models/CliCommandDoc
   sh/property [{sh/path sldb.models/arguments sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/command-path sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/how-it-works sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/id sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/provenance sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/purpose sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/synopsis sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/system sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/tags sh/datatype xsd/string}
                {sh/path sldb.models/usage sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}]})
(sh/NodeShape sldb.models/CodeAnchorDocShape
  {sh/targetClass sldb.models/CodeAnchorDoc
   sh/property [{sh/path sldb.models/annotation sh/maxCount 1}
                {sh/path sldb.models/claim sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/history}
                {sh/path sldb.models/kind sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/normalization sh/minCount 1 sh/maxCount 1 sh/datatype xsd/integer}
                {sh/path sldb.models/recorded-with sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/ref sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/seen sh/minCount 1 sh/maxCount 1}
                {sh/path sldb.models/selection sh/maxCount 1}
                {sh/path sldb.models/tags sh/datatype xsd/string}]})
(sh/NodeShape sldb.models/EvidenceDocShape
  {sh/targetClass sldb.models/EvidenceDoc
   sh/property [{sh/path sldb.models/ended-at sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/head-commit sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/output-sha256 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/started-at sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/subject sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/title sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}]})
(sh/NodeShape sldb.models/GlyphDocShape
  {sh/targetClass sldb.models/GlyphDoc
   sh/property [{sh/path sldb.models/compartments sh/datatype xsd/string}
                {sh/path sldb.models/description sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/fill sh/maxCount 1}
                {sh/path sldb.models/form sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/function sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/icon sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/id sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/keyword sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/kind sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/label sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/label-style sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/model sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/notation sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/shape sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/stroke sh/maxCount 1}
                {sh/path sldb.models/stroke-style sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/title sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/where sh/maxCount 1 sh/datatype xsd/string}]})
(sh/NodeShape sldb.models/LinkDocShape
  {sh/targetClass sldb.models/LinkDoc
   sh/property [{sh/path sldb.models/color sh/maxCount 1}
                {sh/path sldb.models/description sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/draw sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/ends sh/maxCount 1}
                {sh/path sldb.models/form sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/id sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/label sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/line sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/model sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/notation sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/relation sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/relation-type sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/source-end sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/source-label sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/target-end sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/target-label sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/title sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}]})
(sh/NodeShape sldb.models/NotationDocShape
  {sh/targetClass sldb.models/NotationDoc
   sh/property [{sh/path sldb.models/description sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/diagram-type sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/encodings}
                {sh/path sldb.models/glyphs sh/datatype xsd/string}
                {sh/path sldb.models/id sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/layout sh/maxCount 1}
                {sh/path sldb.models/level sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/links sh/datatype xsd/string}
                {sh/path sldb.models/markers}
                {sh/path sldb.models/name sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/palette sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/projection sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/standard sh/maxCount 1}
                {sh/path sldb.models/title sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}]})
(sh/NodeShape sldb.models/PaletteDocShape
  {sh/targetClass sldb.models/PaletteDoc
   sh/property [{sh/path sldb.models/backgrounds sh/minCount 1 sh/maxCount 1}
                {sh/path sldb.models/colors sh/maxCount 1}
                {sh/path sldb.models/description sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/icon-set sh/minCount 1 sh/maxCount 1}
                {sh/path sldb.models/id sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/ink sh/minCount 1 sh/maxCount 1}
                {sh/path sldb.models/kinds sh/maxCount 1}
                {sh/path sldb.models/name sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/title sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}]})
(sh/NodeShape sldb.models/PythonSymbolDocShape
  {sh/targetClass sldb.models/PythonSymbolDoc
   sh/property [{sh/path sldb.models/architecture sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/architecture-spec sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/docstring sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/id sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/imports sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/kind sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/lost sh/maxCount 1 sh/datatype xsd/boolean}
                {sh/path sldb.models/module sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/provenance sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/purpose sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/qualname sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/signature sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/source-path sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/source-sha256 sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/source-span sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/system sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/tags sh/datatype xsd/string}]})
(sh/NodeShape sldb.models/RelationDocShape
  {sh/targetClass sldb.models/RelationDoc
   sh/property [{sh/path sldb.models/attributes sh/maxCount 1}
                {sh/path sldb.models/condition sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/notes sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/relation-type sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/source-id sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/target-id sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/title sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}]})
(sh/NodeShape sldb.models/RelationTypeDocShape
  {sh/targetClass sldb.models/RelationTypeDoc
   sh/property [{sh/path sldb.models/axis sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/cardinality sh/maxCount 1 sh/datatype xsd/string sh/in ["many_to_many" "many_to_one" "one_to_many" "one_to_one"]}
                {sh/path sldb.models/condition sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/description sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/direction sh/maxCount 1 sh/datatype xsd/string sh/in ["directed" "undirected"]}
                {sh/path sldb.models/name sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/source-types sh/datatype xsd/string}
                {sh/path sldb.models/target-types sh/datatype xsd/string}
                {sh/path sldb.models/title sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}]})
(sh/NodeShape sldb.models/RuleDocShape
  {sh/targetClass sldb.models/RuleDoc
   sh/property [{sh/path sldb.models/condition sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/message sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/moment sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string sh/in ["on_check" "on_delete" "on_transition" "on_write"]}
                {sh/path sldb.models/severity sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string sh/in ["alert" "error"]}
                {sh/path sldb.models/subject sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/title sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/where sh/maxCount 1 sh/datatype xsd/string}]})
(sh/NodeShape sldb.models/SpecDocShape
  {sh/targetClass sldb.models/SpecDoc
   sh/property [{sh/path sldb.models/category sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/data sh/maxCount 1}
                {sh/path sldb.models/description sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/diagram-type sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/id sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/nav sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/nodes sh/datatype xsd/string}
                {sh/path sldb.models/notation sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/sha256 sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/spec-path sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/style sh/maxCount 1}
                {sh/path sldb.models/summary sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/title sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/version sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}]})
(sh/NodeShape sldb.models/SpecNodeDocShape
  {sh/targetClass sldb.models/SpecNodeDoc
   sh/property [{sh/path sldb.models/atom-refs sh/datatype xsd/string}
                {sh/path sldb.models/collection sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/contains sh/datatype xsd/string}
                {sh/path sldb.models/data sh/maxCount 1}
                {sh/path sldb.models/description sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/element sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/id sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/kind sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/refs sh/datatype xsd/string}
                {sh/path sldb.models/spec sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/title sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}]})
(sh/NodeShape sldb.models/SubscriptionDocShape
  {sh/targetClass sldb.models/SubscriptionDoc
   sh/property [{sh/path sldb.models/event-types sh/datatype xsd/string}
                {sh/path sldb.models/listener sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/model sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/name sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/title sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/where sh/maxCount 1 sh/datatype xsd/string}]})
(sh/NodeShape sldb.models/SurfaceDocShape
  {sh/targetClass sldb.models/SurfaceDoc
   sh/property [{sh/path sldb.models/commands sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/how-it-works sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/id sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/provenance sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/purpose sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/surface sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/system sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/tags sh/datatype xsd/string}]})
(sh/NodeShape sldb.models/ViewDocShape
  {sh/targetClass sldb.models/ViewDoc
   sh/property [{sh/path sldb.models/description sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/direction sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/id sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/layout sh/maxCount 1}
                {sh/path sldb.models/name sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/nodes}
                {sh/path sldb.models/notation sh/maxCount 1 sh/datatype xsd/string}
                {sh/path sldb.models/params}
                {sh/path sldb.models/relations sh/datatype xsd/string}
                {sh/path sldb.models/sections}
                {sh/path sldb.models/title sh/minCount 1 sh/maxCount 1 sh/datatype xsd/string}]})
