# SLDB Addressability Model

The store is a database of addressable things over Markdown. You never open a Markdown file
to read or change a value: you name the thing by address and SLDB reaches it. The Markdown
stays canonical; the address is how you name what is in it.

This document is the contract of the one address grammar of the ADR
[One Address Grammar, Two Spaces](architecture/one-address-grammar-two-spaces.md) (decisions
D1-D7, with D4 and D5 confirmed by the owner on 2026-11-26). Every example in this document
is a case of `test/components/sldb/store/test_address_grammar_spec.py`.

## One rule

**Name by address. SLDB owns the file.** An address names a thing in a store, never the
place where that thing happens to live on disk.

## The two spaces

Both spaces live under the namespace a store gives, and neither depends on where a thing
is stored:

- **Structural** (`st`): the position of a thing in the containment tree of the store.
  One thing has one structural address and one structural address names one thing. It is
  its identity, and it is the node id of the graph: a value inside a document is not a
  node of its own, so its graph identity is the address of its document and the value is
  reached by the path the full address carries after the document.
- **Semantic** (`se`): what a thing is or is about, as a position in the DAG of tags.
  One semantic address names a set of things and one thing answers to several semantic
  addresses. A semantic address resolves to structural addresses.

A relation type and an anchor are documents and are addressed as documents. A tag is
addressed only in the semantic space.

## The canonical grammar

```
[store:]st                              the store itself
[store:]st/<Model>                      a model
[store:]st/<Model>/@<field>             a field of the model (its schema)
[store:]st/<Model>/<doc>                a document
[store:]st/<Model>/<doc>/<field>/<sub>… a value inside the document
[store:]st/<Model>/<doc>#<section>      a section of the document
[store:]se/<tag.with.dots>              everything that carries that meaning
```

The prefix `store:` names the store that owns the thing; leaving it out names the local
store. The name `local` also names the local store and is dropped when an address is
printed, so the printed form of a local address never carries a prefix. A model is
qualified by the store that owns it: the same model name in two stores is two different
things, and each is named with the prefix of its owner. An edge may end at any structural
address, not only at a document.

| Form | Example | Names |
|---|---|---|
| the store | `st` | the local store |
| a named store | `b:st` | the store linked as `b` |
| a model | `st/Book` | the model `Book` |
| a model in a named store | `b:st/Book` | the model `Book` of the store `b` |
| a field of a model | `st/Book/@title` | the schema of the field `title` of `Book` |
| a document | `st/Book/my-book` | the document `my-book` of `Book` |
| a value | `st/Book/my-book/title` | the value of the field `title` |
| a nested value | `st/Book/my-book/rows/2/status` | a cell: item `2` of `rows`, key `status` |
| a value in a named store | `b:st/Book/my-book/title` | the value of `title` in the store `b` |
| a section | `st/Book/my-book#overview/roadmap` | the section under `overview`, then `roadmap` |
| a meaning | `se/type.knowledge.anchor` | every document carrying that tag or one below it |
| a meaning in a named store | `b:se/type.note` | that meaning in the store `b` |
| the semantic root | `se` | the top-level tag segments |

### The parts

- The segment after `st/` is the model. The segment `@<field>` right after the model is a
  field of the model itself (its schema), which is how a field of the schema is told apart
  from a document of the same name.
- The segment after the model, when it is not `@<field>`, is a document. Segments after
  the document form the path to a value: a name reaches a key of a dict value, a
  zero-based number reaches an item of a list value, and the two mix as deep as the value
  goes.
- The part after `#` is a section: its heading path, one heading per segment. A section
  address carries no value path: the `#` comes right after the document.
- In the semantic space the tag keeps its dotted form after `se/`; its segments are the
  path of the tag in the DAG.
- No segment is empty, no segment contains a space, and the only characters with a meaning
  of their own are `/`, `#`, `@` at the start of the model's field segment, `:` in the
  store prefix, `+` at the end of the model segment and the wildcards below. There is no
  escaping: a name that would need one cannot be addressed until it is renamed.

## Address and location

An address is not a location. A file path says where a document is stored today, and a
reference to a Python class says where a model is defined today; a document can move to
another file and a model to another module without changing what either one is, so
neither spelling is an address and neither is accepted as one. Only the grammar above
names a thing.

## Families and wildcards

Three spellings name more than one thing. They are patterns: they are accepted as input,
they resolve to a list, and no printed address ever carries them.

| Pattern | Example | Names |
|---|---|---|
| a family | `st/Book+` | the model `Book` and every model that descends from it |
| a family document | `st/Book+/my-book` | the document `my-book` in `Book` or in a descendant |
| a wildcard document | `st/Book/chapter-*` | every document of `Book` whose name matches |
| a wildcard value | `st/Book/*/title` | the value `title` of every document of `Book` |
| a wildcard meaning | `se/type.*` | every tag one segment below `type`, and what carries them |
| a deep wildcard meaning | `se/type.**` | every tag below `type` at any depth, and what carries them |

The `+` closes the model segment and means the family of that model, matched through each
document's model as the family form has always matched. In a document or value segment,
`*` matches any run of characters within that one segment and `?` matches one character.
In a tag, `*` matches one segment and `**` matches any depth. A semantic address without
wildcards already names a set: the tag and every tag below it in the DAG.

## Decisions the ADR left open

These are the simplest readings that satisfy the ADR; they are part of this contract.

1. **The store itself is addressable** as `st` (with a prefix, as `b:st`), and the
   semantic root as `se`. Both are the degenerate case of their space, with no segment.
2. **The model's field is the only `@` segment**, and it stands alone: an address names
   either a field of the model or something inside a document, never both.
3. **A section carries no value path.** The `#` follows the document directly; a value
   and a section of the same document are two addresses.
4. **The printed form drops `local:`** and keeps any other store prefix. Parsing accepts
   `local:` and prints the address without it.
5. **Patterns are input only.** A family or a wildcard parses and resolves to a list; an
   address that names one thing never prints with `+`, `*` or `?`.
6. **A semantic address is printed with its tag dotted**, exactly as the tag is written
   in the DAG; only the `se/` prefix is new.
7. **Field, document and tag names are case-sensitive** and are printed exactly as the
   store keeps them; parsing never changes the case of a segment.

## Equivalence with the old spellings

Four spellings wrote the same addresses before this grammar. They were input aliases until
the consumers migrated (AD08); since AD09 they are retired. As input, `sldb://...`,
`st.{...}`, `se.`/`gse.` and `docs/<Model>/...` are an `AddressError` that names the
canonical form of the table (`sldb.store.address_retired`); only the migration command
`sldb edges canonicalize` still reads them, to rewrite RelationDoc ends. The export id
`Book:my-book` is not retired: it is a document's id across the API and in reference
fields, and it reads as `st/Book/my-book`. Every output prints only the canonical form. The
global semantic spelling `gse.` maps to a semantic address of the local store, because the
canonical grammar names a store explicitly instead.

| Old spelling | Canonical |
|---|---|
| `st.{Book}.my-book.title` | `st/Book/my-book/title` |
| `st.{Book}.my-book.rows.2.status` | `st/Book/my-book/rows/2/status` |
| `st.{Book}.my-book` | `st/Book/my-book` |
| `st.{Book}` | `st/Book` |
| `st.{Book+}` | `st/Book+` |
| `b:st.{Book}.my-book.title` | `b:st/Book/my-book/title` |
| docs/Book/my-book/title | `st/Book/my-book/title` |
| docs/Book/my-book/rows/2/status | `st/Book/my-book/rows/2/status` |
| `Book:my-book` | `st/Book/my-book` |
| `sldb://model/Book` | `st/Book` |
| `sldb://document/Book:my-book` | `st/Book/my-book` |
| `sldb://document/b:Book:my-book` | `b:st/Book/my-book` |
| `sldb://field/Book.title` | `st/Book/@title` |
| `sldb://section/Book:my-book#overview/roadmap` | `st/Book/my-book#overview/roadmap` |
| `sldb://semantic_tag/type.knowledge.anchor` | `se/type.knowledge.anchor` |
| `sldb://store` | `st` |
| `se.type.knowledge.anchor` | `se/type.knowledge.anchor` |
| `gse.type.note` | `se/type.note` |

### Graph node ids

Every node of the edge index and of a graph snapshot has its canonical address as its id
(edge index version 9, snapshot version 2.0). Three kinds of node are not things of the
store and keep a reference spelling instead of an address:

| Node | Id |
|---|---|
| A relation type (its RelationTypeDoc) | `st/RelationTypeDoc/<name>` |
| A versioned file a RelationDoc points at | `file:<path>` |
| A code anchor | `anchor:<symbol>` |
| A reference that names nothing yet | `unresolved:ref/<value>`, `unresolved:path/<value>`, `unresolved:doc/<name>` |

`sldb://` ids are still read wherever a node id is taken as input; none is written.

## Malformed addresses

A malformed address is an error that names the address as written; it is never an empty
result. These are malformed:

| Address | Why |
|---|---|
| `` | it is empty |
| `st/` | the model segment is empty |
| `st//my-book` | a segment is empty |
| `st/Book/` | the document segment is empty |
| `st/Book/@` | the model's field has no name |
| `se/` | the tag is empty |
| `st/Book/my-book#` | the section has no name |
| `x:st/Book` with an empty store name, written `:st/Book` | the store prefix is empty |

## What an address resolves to

One resolver takes any address of this grammar, in the local store or in a linked one:

| Address | Resolves to |
|---|---|
| the store | the store itself |
| a model | the registered model |
| a field of a model | the field's schema |
| a document | the tracked document |
| a value | the value at the path inside the document |
| a section | the section, with its heading path and line range |
| a meaning | the canonical structural addresses of every document it names |
| a family or a wildcard | the list of the addresses it matches |

An address that names something the store does not have is a typed error that names the
address. A section address breaks when its heading changes, and a list position shifts
when an item is inserted: those two are navigational, while a document address and a
field path are the stable ones. A document keeps its address when its file moves.
