---
sldb:
  by: agent
  at: '2026-11-30T06:17:12Z'
  authority: generated
  via: save_document_payload
id: cmd-sldb-help
system: sldb
command_path: help
synopsis: Curated CLI help.
tags:
- system:sldb
- domain:retrieval
- kind:software
- impl:external
- entity:cli_command
provenance: parser:sldb.cli.parser:build_parser#help; contract-sha256:f69a80d57656b736cbaf6ab20b3819b084c4d76e3c91fa058a97a15920f5fbed
---

# help

## Synopsis

Curated CLI help.

## Purpose

The `sldb help` command: Curated CLI help.

## How It Works

Implemented under src/sldb/cli/parsers/ as the argparse subcommand 'help'. It parses the listed arguments and dispatches to its handler in the sldb CLI runtime over the .sldb store.

## Arguments

```json
{
  "arguments": [
    {
      "names": [
        "--version"
      ],
      "required": false,
      "default": "SUPPRESS",
      "choices": null,
      "nargs": 0,
      "value_type": null,
      "action": "sldb.cli.parsers.core._VersionAction",
      "const": "null",
      "help": "print the version and the git revision, then exit"
    },
    {
      "names": [
        "topic"
      ],
      "required": false,
      "default": "null",
      "choices": null,
      "nargs": "?",
      "value_type": null,
      "action": "argparse._StoreAction",
      "const": "null",
      "help": "stores, models, predicates, docs, fields, sections, ast, find, faq, explore, selfdoc, legacy"
    }
  ],
  "exclusive_groups": []
}
```

## Usage

help
