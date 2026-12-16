# Section Hashes

## Related Concepts

- [Source Hash](source-hash.atom.md)
- [Content Hash](content-hash.atom.md)

## What It Is

The per-section hashes and the document `root_hash` answer: **which section of this
document changed — without rehashing its sisters?** `section_hashes`
(`components/sldb/store/section_merkle.py`) cuts a document's text at the spans its sections index
records, hashes each piece (SHA-256 of the section's lines, or its title when it has no
span), and derives `root_hash` as the hash of the head (frontmatter and title, everything
before the first section) together with every `(section path, hash)` in order. A write
rehashes only the document it changed: its sections, its root, then its model's roster and
the store root — from index rows, never from another document's file. This section level
sits beside `source_hash`/`content_hash`, which sign the whole document and its payload;
the section hashes sign its parts.

## Consumers

- The sections index: each section hash is a row of the `sections_hash` table and the
  `root_hash` a column of the document's row in `.sldb/core/index.sqlite`
  (`sldb.store.io.index_documents`).
- The section rebuild: `record_sections` re-records a document's section hashes and root
  when its contribution is rebuilt (`sldb.store.section_doc_contribution`), replacing only
  that document's rows.
- Readers of the index: `document_root`/`section_hashes` expose the recorded root and
  per-section hashes without opening the Markdown.

## Where It Lives

Computed by `section_hashes`/`record_sections` (`components/sldb/store/section_merkle.py`),
persisted by `index_documents.set_sections` in the `sections_hash` table and the
`documents.root_hash` column of `.sldb/core/index.sqlite`.
