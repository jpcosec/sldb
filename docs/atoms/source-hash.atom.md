# Source Hash

## Related Concepts

- [Content Hash](content-hash.atom.md)
- [Roster Hash](roster-hash.atom.md)
- [Tracked Document](tracked-document.atom.md)

## What It Is

`source_hash` (on `DocumentEntry`, in the index's `documents` row) answers: **did the raw
Markdown text of this document change?** It is the SHA-256 of the file's exact text
(`hash_text`, `components/sldb/store/hashing.py`). It moves on any rewrite — a trailing newline, a
reformat — including one that changes nothing a model can read; that sensitivity is its job.
The purpose of each hash is stated here once; other documents link here instead of restating it.
A store written before the semantic names used a single-letter alias for this value; readers
still accept it, writers only write `source_hash`.

## Consumers

- Diagnostics (`stores check`): recomputed from disk and compared with the recorded value
  (`content_ok`), separating a benign text mutation from a field change.
- The runtime cache: the leaf key `(path, source_hash[, mtime, size])` for a document, in
  memory and on disk, so a moved text misses instead of serving the old extraction.
- The transaction guards: `expected_source_hash` is checked against it before a write.
- The sections and edges shards: each is stamped with the `source_hash` it was built from,
  so a stale shard is rebuilt instead of trusted.
- View revisions: a view's revision hashes the `source_hash` of every document in its rows.
- The roster hash signs it (with `content_hash`) per document name.

## Where It Lives

`DocumentEntry.source_hash` (`components/sldb/store/models/document_entry.py`), computed by
`hash_text` (`components/sldb/store/hashing.py`), persisted as the `source_hash` column of the
`documents` row in `.sldb/core/index.sqlite`.
