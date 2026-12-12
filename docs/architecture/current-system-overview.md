# Current System Overview

This document captures how SLDB works today, not the downstream workflow-domain proposals that now live in the sibling `opsys` repo.

Store layout: see [derived-store-boundary.md](derived-store-boundary.md) (revised 2026-12-07). See the [current CLI tree](current-cli-tree.md) and [review findings](../documentation-review.md) for verified surfaces and known limits.

## What Exists Now

- A Python library for reversible Markdown <-> Pydantic model workflows
- A CLI with direct commands for extract/render/validate, link recovery/composition, and store navigation
- A store subsystem under `.sldb/` for model registration, document tracking, hash-based integrity checks, semantic indexes, and linked-store federation
- Structural store navigation rooted at `st`
- Store-local semantic navigation rooted at `se`
- Federated semantic navigation rooted at `gse`
- Explicit Markdown links with `[[...]]` and transclusions with `![[...]]`

## Core Runtime Layers

1. `StructuredNLDoc` models define the document contract and enforce per-field descriptions.
2. The Markdown engine parses templates and Markdown, extracts typed values, and renders Markdown back.
3. Validation helpers perform roundtrip/idempotency checks.
4. The CLI exposes library, store, link, and query workflows.
5. The store subsystem maintains the derived SQLite index, semantic artifacts, and the store hashes.

## Store Shape Today

The versioned declaration is `.sldb/store.yaml`; everything the index derives from the
Markdown, the code and that declaration lives in `.sldb/core/index.sqlite` and is not
versioned (`.sldb/core/` and the sibling `.sldb_cache/` are git-ignored; see
[derived-store-boundary.md](derived-store-boundary.md) for the decision and its revision):

```text
.sldb/
  store.yaml                 versioned declaration (models, links, predicates, generators, include, policy)
  core/
    index.sqlite             derived index (ignored): documents, models, sections, semantic, edges records
.sldb_cache/                 ignored: other derived caches (graphs, corpus, locks)
```

Store hashes (each stated once, with its purpose and consumers, in its atom under
[`docs/atoms/`](../atoms/store-hash.atom.md); the README table is generated from them):

- `source_hash`: SHA-256 of the document's raw Markdown text — did the text change?
- `content_hash`: SHA-256 of the extracted field payload — did the field values change?
- `field_hashes`: one SHA-256 per field value — which fields moved?
- `roster_hash`: SHA-256 of the model's sorted document list (`name`, `source_hash`, `content_hash`)
- `contract_hash`: SHA-256 of the model's contract (field schema, template and derived metadata)
- `model_hash`: derived from `roster_hash` and `contract_hash` — did anything of this model change?
- `store_hash`: SHA-256 of `[{name, model_hash}]` over every model — did the store change?
- per-section hashes and the document `root_hash`: which section changed?

Semantic artifacts are records of the same derived index (`semantic`, `semantic_dag`
records), not separate files: the store-local semantic node graph (plus explicit
equivalence mappings) and the document-to-semantic-tag materialization.

## Current Constraints

- Model fields must have non-empty Pydantic descriptions
- Registered models are identified by import ref and class name
- Tracked documents are grouped by registered model
- Diagnostics treat missing documents and changed extracted payloads as failures
- Global semantic federation remains explicit through linked stores and semantic equivalence mappings
- Public navigation uses `fields`, `sections`, `find`, and `ast`; raw addresses use `legacy ls|get|glob|find`.
- Semantic tags are explicit model/document metadata, not inferred from prose

## Diagrams

- `docs/architecture/spec2viz/current-components.yml`
- `docs/architecture/spec2viz/current-store-lifecycle.yml`
- `docs/architecture/spec2viz/current-runtime.yml`
- `docs/architecture/spec2viz/current-onboarding-surface.yml`
- `docs/architecture/spec2viz/proposed-deskops-components.yml` <!-- gone -->

Rendered Mermaid outputs are in `docs/architecture/spec2viz/rendered/`.
