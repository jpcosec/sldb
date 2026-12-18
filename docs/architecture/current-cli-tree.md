# Current CLI Tree

Verified from `bases/sldb/cli/parsers/` on 2026-09-13. This lists public command paths; use `sldb <command> --help` for arguments and defaults.

```text
sldb
├── help [topic]
├── faq [question]
├── extract / render / validate
├── init / example
├── stores
│   └── init / add / check / update / semantic-map / semantic-export / list / build / declare / merge-driver / rebuild-index / reconcile / remove / scaffold / prune-missing / install-package
├── models
│   ├── add / update / list / show / validate / create / check / inherit / remove
│   ├── metadata edit
│   ├── template show / edit
│   └── fields add / remove
├── docs
│   └── create / track / update / untrack / delete / retire / show / recover / list / compose / explore / exists / history / replace / select
├── fields
│   └── show / query / create / update / remove / append / clean
├── sections
│   └── show / find / fields
├── find
├── ast
│   └── show / schema
├── explore / lint
├── serve
├── anchors
│   └── check / record
├── edges
│   └── init / rebuild / check / show / referrers / rewrite / canonicalize / unresolved / take / states-check
├── graph
│   ├── list / get / query / similar / central / components / cycles / neighborhood / order / path / ingest-sldb / sparql / export-rdf
│   ├── project edges / nodes / missing
│   └── snapshot save / load
├── mcp
├── primitives-mcp
├── move
├── notations
│   └── list / resolve / sync / validate / view / from-graph
├── plugins
│   └── lint
├── rules
│   └── check / explain
├── semantic
│   ├── show
│   ├── equivalent add
│   └── parent add / remove
├── tags
│   └── check / namespaces / tree
├── views
│   └── list / run
└── selfdoc
    └── scan / sync / check / python-scan / python-sync / python-check
```

## Command Groups

- Direct model workflows: `extract`, `render`, `validate`; no store required.
- Plugin checks: `plugins lint` (the domain interface of a plugin, `architecture/plugins.md` §6).
- Store workflows: `stores`, `models`, `docs`, `fields`, `sections`, `find`, `ast show`.
- Structural inspection: [AST/IR CLI queries](../ast_query_primitives.md).
- HTTP access: `serve --store PATH --pythonpath PATH`, default `127.0.0.1:8787`; optional `--cors`.
- Onboarding and source search: `help`, `faq`, `explore`. FAQ and explore paths are working-directory-relative, not store-anchored.
- Bootstrap and maintenance: `init`, `example`, `lint`.
- Code-derived CLI reference: `selfdoc scan|sync|check`; see [self-documentation](../self-documentation.md).
- Raw address queries were the retired `legacy` group; fields are read through `docs show`, `fields show` and `find` (see [addressability](../addressability_model.md)).

The singular aliases (`ls`, `get`, `glob`, `raw-find`, `recover`, `compose`) and the `legacy` group were retired 2026-12-14 (fase 1): no workspace consumer used them in code or tests. `recover` and `compose` remain under `docs`.

The HTTP implementation exposes `GET /health`, `/schema`, `/graph`, `/semantic-export`, and `POST /save`; it does not expose every CLI command as an HTTP route.
