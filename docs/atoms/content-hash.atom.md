# Content Hash

## Related Concepts

- [Source Hash](source-hash.atom.md)
- [Field Hashes](field-hashes.atom.md)
- [Roster Hash](roster-hash.atom.md)

## What It Is

`content_hash` (on `DocumentEntry`) answers: **did the extracted field values of this
document change?** It is the SHA-256 of the extracted payload serialized with sorted keys
(`hash_payload` over `codec.extract(model, text)`, `components/sldb/store/hashing.py`), so dict key
order never moves it and a changed field always does. Text that moves while `content_hash`
holds still is a benign mutation (reformat, trailing newline); `content_hash` moving is a
real change to the data. Readers still accept the older single-letter alias; writers only
write `content_hash`.

## Consumers

- Diagnostics (`stores check`): compared with the payload re-extracted from disk
  (`fields_ok`); a mismatch is a data mutation, not a reformat.
- Optimistic concurrency: it is the token a `/save` (and `apply_batch`'s
  `expected_content_hash`, and the `expected` payload check) compares against what the
  caller read, so a write never silently overwrites a field change it did not see.
- Anchors: the pin of a target combines the model's contract with the target's
  `field_hashes`, whose whole-payload form is this hash (`docs/architecture/anchoring.md`).
- The roster hash signs it (with `source_hash`) per document name.
- The semantic export emits it under both its semantic name and the older alias: that pair
  is a frozen v1 contract, not a second hash.

## Where It Lives

`DocumentEntry.content_hash` (`components/sldb/store/models/document_entry.py`), computed by
`hash_payload`/`hash_fields` (`components/sldb/store/hashing.py`), persisted as the `content_hash`
column of the `documents` row in `.sldb/core/index.sqlite`.
