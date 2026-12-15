EXPLORE_HELP = """sldb explore

Deep search over markdown docs and Python docstrings.

Use this when curated help is not enough and you want to inspect the written knowledge in
`docs/`, `README.md`, `.sldb/README.md`, or Python docstrings across `src/`.

Examples:
  sldb explore store
  sldb explore StructuredNLDoc --source docstrings
  sldb explore compose --source docs
  sldb explore 'semantic.*physical' --regex --source all

Flags:
  --source all|docs|docstrings  Restrict where SLDB searches
  --regex                       Treat the term as a regex
  --docs-root PATH              Docs directory to scan, default `docs`
  --code-root PATH              Python source directory to scan, default `src`
  --max-results N               Limit result count, default 20
"""

EDGES_HELP = """sldb edges

Typed nodes and edges of the store: the edge index.

Every sldb write keeps one shard per document under `.sldb_cache/edges/<Model>/<doc>.yaml`,
stamped with the document's hash_c. Documents, sections, models, fields and tags are nodes;
a RelationDoc is an edge typed by a RelationTypeDoc; an anchor document names what its ref
points at. Reading composes the shards (and the linked stores'); nothing is rebuilt on read.

Examples:
  sldb edges init
  sldb edges show Reservation:res-1
  sldb edges show sldb://model/Table --relation has_document
  sldb edges show Table:table-12 --to --relation assigned_to
  sldb edges check --exclude-tag type.pron.move
  sldb edges rebuild

Subcommands:
  init     Register RelationTypeDoc/RelationDoc and track the builtin relation types
  show     Edges from (or --to) a document or node, as JSON
  check    Validate every edge against its relation type; exit 1 on errors or stale shards
  rebuild  Bring the index current; only shards whose document moved are rewritten
"""
