# Field Hashes

## Related Concepts

- [Content Hash](content-hash.atom.md)
- [Source Hash](source-hash.atom.md)

## What It Is

`field_hashes` answers: **which fields of this document moved, not just whether any did?**
It is a map from field name to the SHA-256 of that field's extracted value alone
(`hash_field_map_of`, `components/sldb/store/hashing.py`: each value goes through the same
`hash_payload` as the whole-payload `content_hash`). It is a sibling of `content_hash`,
never a replacement: `content_hash` stays the whole-document signature and the
optimistic-concurrency token. An empty map means "could not be calculated" (a store written
before this field existed, or a document whose Markdown no longer extracts) — never "no
field changed"; a consumer with nothing to compare against falls back to the whole document.

## Consumers

- Diagnostics (`stores check`): the diff against the map recomputed from disk names the
  changed fields (`changed_fields`) behind a `fields_ok` mismatch.
- Anchors: a pin's target hash is built from the target's `field_hashes` under its
  contract (`docs/architecture/anchoring.md`), so a field change moves the pin.
- Per-field consumers in general: anything keyed by `Model/doc#field` (for example a
  per-field embedding index) redoes only the fields whose entry moved.
- The edges projection carries a document node's whole `field_hashes` map.

## Where It Lives

`DocumentEntry.field_hashes` (`components/sldb/store/models/document_entry.py`), computed in the
same single extraction as `content_hash` (`hash_fields_with_map`), persisted inside the
document's index record in `.sldb/core/index.sqlite`.
