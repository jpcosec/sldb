SECTIONS_HELP = """sldb sections

Section context and navigation.

Sections are heading-based views over tracked docs. Use them when a shallow `title + body`
document model still needs deeper navigation through headings, breadcrumbs, and local
context terms.

Examples:
  sldb sections show docs/roadmap
  sldb sections find tasks --in semantic
  sldb sections find tasks --where '"Roadmap" in breadcrumbs'
  sldb sections fields docs/roadmap/roadmap
  sldb sections fields docs/roadmap/roadmap/tasks

Subcommands:
  show    List sections in a document with context
  find    Search sections by term or section context predicate
  fields  Show fields owned by a section path
"""

STORES_HELP = """sldb stores

Store lifecycle commands.

A store is the `.sldb/` workspace for model registrations, tracked doc indexes and hashes:
`store.yaml` (what it declares, versioned) and `core/index.sqlite` (the index, derived from
`store.yaml` and the Markdown, ignored by git and built again on the next open when missing).
Other caches (graphs, locks, composed indexes) live in `.sldb_cache/`, a sibling of `.sldb/`,
also ignored. `stores init` writes the `.sldb_cache/` and `.sldb/core/` lines in the root
`.gitignore`; `stores check` errors (`stores/declaration_ignored`) when git ignores
`store.yaml` and alerts (`stores/core_not_ignored`, `stores/cache_not_ignored`) when the index
or the cache is not ignored. A store from before 2026-11-04
kept its cache at `.sldb/runtime/`: `stores migrate-layout` moves it, drops the journal and
rewrites the `.gitignore`.

A local `.sldb/` is the normal project workflow, but a global `~/.sldb/` can also exist and
local takes precedence when both are present. When no local store exists, store-based
commands tell you whether a global store was found and whether you should pass `--store`.

Examples:
  sldb stores init --path .
  sldb stores add ~/.sldb/shared --name shared
  sldb stores check --store .sldb
  sldb stores update --store .sldb --pythonpath src
  sldb stores migrate-layout --store .sldb
"""

FAQ_HELP = """sldb faq

Browse onboarding questions without opening the whole FAQ markdown file.

Examples:
  sldb faq
  sldb faq 2
  sldb faq store
  sldb faq semantic --format yaml

Behavior:
  no question    List available questions with indexes and slugs
  index          Show one question by number
  slug/text      Show the first matching question by slug or text fragment
"""


