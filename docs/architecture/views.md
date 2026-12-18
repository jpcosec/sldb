# Composed views: a `ViewDoc` with sections, evaluated by `run_view`

`sldb.api.run_view(store, name, params)` evaluates a composed view: a `ViewDoc` (the model of
`sldb.models.notation_models`, SV01) whose `sections` say which documents to read and what each
row carries. It is node GD25 of the plan `generalizar-desde-deskops`: a status view, a list or a
report that a consumer used to assemble in its own code is now a document of the store that
sldb evaluates, serves and revisions. A `ViewDoc` without `sections` is a projection view of
the graph (SV02, `/views/projection*`), untouched.

There is no extension point in Python (decision DA1): no view provider, no `computed` field.
A fact sldb does not derive (the result of a build, a review that happened outside) is a
document the consumer writes to the store, linked to the document it is about; the view reads
it through `select`, `edges` or `rules` like any other document.

## The document

```yaml
id: tablero
name: tablero            # the view's name; `projection` is reserved and refused on write
title: Tablero
params:                # list of {name, required, default}; every value is a string
  - {name: owner, default: ana}
sections:              # ordered; each key is a key of the result
  - key: cards
    select: {model: Item}                 # a selector of `select_documents` (selectors.md)
    fields: [title, status, owner]        # projected fields of each row; `*` = all (default)
    group_by: status                      # groups the rows by this field...
    group_order: [open, review, done]     # ...in this order (a value without rows still appears)
    edges:                                # neighbours added to each row, one key per entry
      - {relation: depends_on, direction: out, as: depends_on, fields: [title, status]}
      - {relation: depends_on, direction: in, as: blocked_by}
      - {relation: item, direction: in, as: receipts}
    rules: [owned]                        # RuleDocs evaluated on each row (`findings`)
    transitions: {from_field: stage, relation: moves_to}   # `holding`, `blocked` and `waiting` per row
    computed:                             # fields no document stores, one per entry
      - {name: lead, tag_prefix: "lead:"}            # the value of the first tag `lead:<x>`, else null
      - {name: ready, expr: 'nonempty(owner)'}       # whether the predicate holds on the row's payload
    order:                                # a list field sorted by a declared order of its values
      - {field: checks, order: [lint, tests, review]}
  - key: mine
    select: {model: Item, where: "owner = {owner}"}
    fields: [title]
  - key: receipts
    select: {model: Receipt}
    within: {section: cards, relation: item}   # each receipt goes inside the card it points at
```

What one document must say on its own is checked by the model's validators when it is
written (`create_document`, `save_document_payload`, `sldb docs ...`): `params` is a list of
`{name, required, default}` with unique identifier names (a required param has no default);
section keys are unique; `select` is a non-empty mapping of selector keys (`ref`, `prefix`,
`path_glob`, `model`, `where`, `include_linked`) whose strings are not blank and whose
`where` parses; every `{param}` a selector value references is declared; `edges` entries have
a `relation` and a `direction` (`out` | `in`), and their optional `fields` is a list of
non-blank field names; `transitions` is `{from_field, relation}` and
optionally `from_model` and `gates` (a row key), where `relation` is one relation type or a non-empty list of them; the name `projection` is refused. A rejected document is not written.

Whether a rule names a RuleDoc the store has depends on the store, so `run_view` checks it:
an unknown rule is `SLDBDocumentTargetError` naming the view, the section and the rule.

## Params

`{name}` in a selector value is filled when the view runs. In `where` the value enters as a
string literal of the predicate (`owner = {owner}` runs as `owner = "ana"`; a value holding a
double quote is refused); in any other key it enters as text (`prefix: "{team}-"`). Values
are strings by every route: `--param k=v` (repeatable; a repeated key is a usage error),
`?k=v` on HTTP, a `dict[str, str]` in Python. A param not declared is an error naming it; a
required one that is absent is an error naming it; a default applies when the param is absent.
The result's `params` are the values the view ran with.

## The result

```json
{"view": "tablero", "params": {"owner": "ana"}, "revision": "<sha256>",
 "sections": {"cards": {"groups": [{"value": "open", "rows": [...]}, ...]},
              "mine": {"rows": [...]}}}
```

A section without `group_by` is `{"rows": [...]}`, in selection order (by path, the local
store's rows first). With `group_by` it is `{"groups": [{"value", "rows"}]}`: first the
values of `group_order`, each present even with no rows (the columns of a status view do not disappear),
then the other values sorted, then, only when there are such rows, the rows without the field
under `"value": null`.

A section's `computed` entries add fields to every row that no document stores and no consumer
code computes; each is exactly one of `tag_prefix` (the value after the prefix of the first tag in
the payload's `tags` that starts with it, `null` when none does) and `expr` (whether a predicate of
the rules language, `rules-language.md`, holds on the row's payload: `true` or `false`). Both read
the row's payload as the section has it: the index projection, plus the complete payload when the
section loaded it for a named field the projection lacks. A computed field replaces a field of the
same name. An `order` entry sorts a list the row shows: first the values its `order` declares, in
that order, then the others sorted by their text; a field that is not a list stays as it is. An
`expr` that does not parse, an entry with both or neither source, or one without a name is refused
when the ViewDoc is written. A section without `computed` or `order` dumps and runs as before.

A section with `within: {section, by | relation}` goes inside the rows of another section of
the view. It is evaluated once, like any other, and then shared out: a row goes inside every
parent row it names, by `by` (a field of the row holding the parent's export id or name, or a
list of them) or by `relation` (its outgoing edges of that type). Each parent row gets the
nested section's key with its rows, in selection order (an empty list when none names it), and
the nested section's own entry in the result is `{"within": <parent key>, "orphans": [...]}`:
the rows that name no parent row, never dropped. A nested section may hold another one at any
depth. A `within` that names no other section of the view, forms a cycle, sits next to a
`group_by`, or declares both or neither of `by` and `relation` is refused when the ViewDoc is
written. The `revision` covers the rows of every section, nested ones included.

Each row is `{export_id, model, name, path, version, fields}`. `version` is the document's
`content_hash`, the token `apply_batch` checks as `expected_version`: a client edits a row with it
(a row from a linked store has `version` null; edit it through its own store). `fields` holds the projected fields the
section asked for (the edge index's payload projection: top-level scalars and lists of
scalars; `*` = all of them; a field the document lacks is `null`). A field the section names
that the projection lacks — a nested model, a list of them, or a field outside `__indexed__` —
is read from the document itself, serialized as the extracted payload holds it (so a consumer
asks for a list of nested models in `fields` instead of reading the document apart); only
the documents of the rows that name such a field are loaded (by model and name/path, once
per evaluation), so the extra cost is proportional to those rows, never to the store, and
`*` still means every projected field. Plus,
only when the section declares them:

| Key | Declared by | Value |
|---|---|---|
| one per `edges` entry, named by its `as` (default `<direction>:<relation>`) | `edges` | the sorted neighbours reached along that relation in that direction: the index's neighbours (a relation type, or a declaring field of a references or contains (containment) edge) first, then, when the store declares a `project_graph` (GD21), the project graph's for the same relation, each as the document's export id when the index tracks it and as its project node id otherwise, without duplicates. Without `fields`, each neighbour is that id, exactly as before. With `fields: [...]` on the entry, each neighbour is `{export_id, version, fields}` in the same order: `version` is the neighbour document's `content_hash` (null for a linked or untracked neighbour, as a linked row's), and `fields` holds those fields of the neighbour read from the index projection like a row's (`*` = every projected field; a field the document lacks is `null`; a named field the projection lacks is read from the neighbour's document itself, loading only those neighbours' documents) |
| `findings` | `rules` | the findings (`Finding.as_dict()`: level, code `rules/<name>`, subject, what, fix, document) of the named rules that apply to the row's document and do not hold, as `sldb rules check` reports them; `what` carries the clause that decided it |
| `holding`, `blocked` | `transitions` | what `edges_holding` and `edges_blocked` answer for the node whose id is the row's `from_field` value (`Model:name`), with the row's projected payload as subject and the row's document for its `on_transition` rules: each edge with its `effects` and, in a store with RuleDocs, its `findings`; an `error` finding moves every edge to `blocked`. Both empty when the row has no `from_field` value |
| `waiting` | `transitions` | the edges leaving that node (along every listed relation) whose condition does not hold on the row's payload yet, as `edges_from` dumps them, without effects or findings: with `holding` and `blocked` they are every edge leaving the node. `from_model` qualifies a bare `from_field` value (`open` with `from_model: Stage` leaves from `Stage:open`). The payload includes the `<field>__effective` values of `__inherits__` (model-authoring.md), so a condition reads an inherited value by that name |
| `<gates>`, `<gates>_holding`, `<gates>_total` | `transitions.gates` | with `gates: <key>`, the three lists above merged into one list of gates, one per relation in the order `relation` lists them: its first edge in `holding`, else in `blocked`, else in `waiting` (a relation with no edge out of the node has none). Each gate is `{relation_type, target, condition, holds, summary, findings}`: `target` is the last segment of the edge's target, `holds` is true when it came from `holding`, `summary` the first non-empty `what` among its findings, up to ` \| `. `<key>_holding` counts the gates that hold and `<key>_total` all of them |
| `<as>` (and `errors`) | `joins` | each join resolves a list of references against the rows of another section (`{over, from_field, section, as, back_by, unresolved, error, complete, source, also}`, see `ViewJoin`): a reference is a row's export id, address, name, path, file stem, payload `id`, or what follows its last `:`. `over: self` joins the row; `over: <field>` joins each mapping of that list field, and `back_by` then adds, by path and without repeating, the rows whose field names the mapping's `id`. Each entry is `{export_id, address, fields}` (plus `source`); an unresolved reference is skipped, or with `unresolved: error` stays as `{ref, resolved: false}` and adds `{reference, cause}` to the row's `errors`. `complete: <field>` marks the mapping (or row) true when every entry has that field true. `also` adds the references of another section's first row after the row's own |

## The revision

`revision` is the sha256 of: the `source_hash` of every document in the rows (sorted) and,
when an `edges` entry declares `fields`, of every neighbour document it returned, the
`content_hash` of the ViewDoc and of every RuleDoc a section used, and the store's shards
signature. The shards signature is always in, because a new edge reaching a row (another
document that starts pointing at it) moves the shards and not the row's own document; so
edges, rules and transitions are covered, and editing a neighbour a section reads moves it too. Writing a document of the rows, editing the ViewDoc
or a RuleDoc, or writing any document that moves the shards changes it (it keys the whole
result, so it is not a per-document ETag: a UI uses each row's `version` for that); two evaluations with
nothing written in between give the same value. A surface no document models (a file the
project graph reads, say) does not move it.

## A view from a linked store

A `ViewDoc` need not live in the store that runs it (H9; deskops ships its views only in its
package store, decision DA4, and a desk reaches them through the link). `run_view`, `list_views`
and therefore `views run|list` and `GET /views[/<name>]` read the composed index (the store and
the stores it links to, where a linked document is `<link>:ViewDoc:<name>`):

- **Which one a name means.** The local `ViewDoc:<name>` first; else the only linked ViewDoc with
  that name; `<link>:<name>` names a linked one directly. Two or more linked ViewDocs with the
  name and no local one is `SLDBDocumentTargetError('Ambiguous view: <name> (linked in <s1>, <s2>)')`
  (`docs/missing`, 404): sldb does not pick one.
- **Where its file is read.** From the root of the store that tracks it (the linked one), which
  the index records in the node's `facets.source.store_path`, through the read guard of
  `sldb.store.source_read`: a path that resolves outside that root or is a symlink is not read
  (`SLDBDocumentTargetError` naming `outside-root` or `symlink`).
- **What it reads.** The sections select, project and join over the store that calls, never over
  the store the ViewDoc comes from: the view is a definition, the calling store is the data.
- **The catalogue.** `list_views` lists local and linked views by name; a linked view whose name
  another view also has (local or linked) is listed `<link>:<name>`, which `run_view` accepts.
- **The revision** takes the ViewDoc's `content_hash` from the shard of the store that tracks it,
  so editing a linked view moves it too.

## What a run reads (H11)

`run_view` composes the edge index of the calling store alone; it reads the linked stores too
only when something the view evaluates can name one: a section whose `select` has
`include_linked` true or a `ref` or `prefix` behind a link's alias (after the params are filled),
a section with `edges` or `transitions` when a declared reference of the calling store's own
documents names a document behind a link alias, or a ViewDoc that only a linked store tracks
(H9). The criterion reads the definition, never a fixed list, and is conservative: when any
section needs the linked stores, all of them are read. The result does not change: the
revision's shards signature is the calling store's, and a change in a linked store moves the
revision of a view that selects from it (through the rows it reads) and no other.

The composed index outlives the process: `.sldb_cache/composed/<request>.json` of the calling
store holds it (plain JSON, never executed) with the key it was composed under: every federated
store's shard and document-shard state, the models' contracts and this sldb's index version.
Another key, a missing or unreadable file is a miss: the shards are read as before and the file
rewritten. The files a document moved to from outside sldb (`stale`) are checked on every read
against the files on disk, as before.

The document rows `select_documents` chooses from (each tracked document's `export_id`, model,
name, path and the model's bases) are recomposed in memory on every call from the documents and
models indexes (`store/query_engine/document_candidates.py`); nothing is kept on disk between
processes and a read never writes. (They used to be cached as `.sldb_cache/document_rows/<id>.json`,
H11b; see `docs/architecture/composed-and-dirty-in-sqlite.md` for the measurement behind dropping
that file.) A document written, tracked or removed is seen by the next run; a `stores build` sweeps
any legacy `document_rows/` (and `documents_dirty.json`) an older sldb left behind.

Measured on the H11 benchmark layout (deskops ef84b70d, `sldb views run board`, new process,
median of 5, store built): 2.16 s before H11b, 1.44 s after. Of that, `import sldb.api` is 0.45 s
(0.54 s before: `networkx` is imported on first use, `sldb/store/graph/analysis/lazy_networkx.py`)
and `store.yaml` is read with libyaml. The first run after `stores build` (no disk cache) takes
6.5 s (6.7 s before). The under-1-s goal is not reached: what remains is the import of the
package's pydantic models (0.45 s), the composed index JSON (0.13 s), `live_stale` over 1,325
documents (0.3 s under profile) and the view itself.

## CLI and HTTP

- `sldb views run NAME [--param k=v ...] [--store] [--pythonpath] [--format]`: the result
  (`--format json` emits it exactly; the text form lists each section's groups and ids).
- `sldb views list`: `{"views": [{name, title, params, sections: [key...]}]}` of the ViewDocs
  with sections, by name. The projection views stay in `sldb notations` / `GET /views/projection`.
- Both take the standard envelope (`--envelope`): `ok`, `command`, `store`, `data` (the JSON
  above), `warnings`; on failure `error: {type, message}` (`docs/missing` for an unknown view
  or rule, `validate/rejected` for a param or a projection view, `cli/usage` for a malformed
  or repeated `--param`).
- `GET /views` answers what `views list --format json` prints. `GET /views/<name>?k=v` answers
  what `views run` prints, with `ETag: "<revision>"`; a request whose `If-None-Match` names it
  (weak or strong, or `*`) gets `304 Not Modified` with the `ETag` and no body. 404 for an
  unknown view, 400 for a projection view or a param the view rejects. `/views/projection*`
  (SV02) keeps answering as before.

## Static site export

`sldb.api.export_static_site(store, output, cover_view=NAME, page_views=..., pythonpath=..., item_renderer=...)`
exports a composition as a static HTML site (the static reader mode of the editor contract,
`docs/architecture/surface-is-an-editor-contract.md` point 6): it evaluates the cover view once
and writes `index.html` linking one page per distinct document of its sections, in cover order.
The cover may instead be a composition document (`cover_document=REF`, or a `cover_view` naming
one): its payload `categories` (the format the surface mounts, each with its items under
`diagrams`/`items`/`documents`/`entries`) become the index sections and each item's document
(`ref`/`document`/`export_id`, `model`+`name`/`id`, or a bare `id`/`name`/`key`) gets its page.
`item_renderer`, when passed, is called per page with the document (payload mapping plus
`export_id`/`model`/`name`, also as attributes) and its returned HTML/SVG is embedded verbatim
in that page; without it the page keeps the sheet and JSON as before.
A page view is a view declaring exactly one parameter, run with it set to the document name;
`page_views` names which view serves which model (`{model: view}`), lists candidates tried in
order, or is discovered as every view besides the cover with one required parameter. Each page
carries the document's payload sheet and rendered Markdown body, its page view's result embedded
as JSON, links to the exported documents its payload references and to the exported referrers
that reference it, and the site carries `search-index.json` with a `search.html` over it and a
`manifest.json` of what was written. No timestamps or paths enter the files: regenerating an
unchanged store gives the same bytes, and pages a previous export listed in the manifest that
this one no longer generates are removed. The report is a `StaticSiteReport` (`cover`, `pages`,
`files`). Test: `test/components/sldb/views/test_static_site_export.py`.

## Reading cost

One evaluation loads the edge index once, builds the rule graph once (only when a section has
`rules` or `transitions`) and reads it over one view of the index shared by every row, and
builds the project graph once (only when `store.yaml` declares one and a section has `edges`),
and loads the complete payloads of just the rows naming a field the projection lacks
(only when a section names such a field), and likewise of just the neighbours naming one
(only when an `edges` entry declares `fields` and a neighbour's projection lacks one).
The tablero above over 200 items evaluates warm in well under a second (q12, measured in
`test/components/sldb/views/test_views.py`).
