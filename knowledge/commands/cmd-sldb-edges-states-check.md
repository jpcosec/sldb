---
id: cmd-sldb-edges-states-check
system: sldb
command_path: edges states-check
synopsis: Every state a git range moved was a transition taken (models with __state_machine__);
  exit 1 on a break.
tags: []
provenance: parser:sldb.cli.parser:build_parser#edges states-check; contract-sha256:26f9e8602495e683bd4b4a5aa20bcc678d7236252703e9d634421353f28acf36
---

# edges states-check

## Synopsis

Every state a git range moved was a transition taken (models with __state_machine__); exit 1 on a break.

## Purpose

Not documented.

## How It Works

Not documented.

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
        "--since"
      ],
      "required": true,
      "default": "null",
      "choices": null,
      "nargs": null,
      "value_type": null,
      "action": "argparse._StoreAction",
      "const": "null",
      "help": "Git revision the range starts at (exclusive), e.g. origin/main or HEAD~10"
    },
    {
      "names": [
        "--until"
      ],
      "required": false,
      "default": "\"HEAD\"",
      "choices": null,
      "nargs": null,
      "value_type": null,
      "action": "argparse._StoreAction",
      "const": "null",
      "help": "Git revision the range ends at (default HEAD)"
    },
    {
      "names": [
        "--store"
      ],
      "required": false,
      "default": "null",
      "choices": null,
      "nargs": null,
      "value_type": null,
      "action": "argparse._StoreAction",
      "const": "null",
      "help": "Store path"
    },
    {
      "names": [
        "--pythonpath"
      ],
      "required": false,
      "default": "null",
      "choices": null,
      "nargs": null,
      "value_type": null,
      "action": "argparse._StoreAction",
      "const": "null",
      "help": "Project path"
    },
    {
      "names": [
        "--format"
      ],
      "required": false,
      "default": "\"text\"",
      "choices": [
        "\"text\"",
        "\"json\"",
        "\"yaml\""
      ],
      "nargs": null,
      "value_type": null,
      "action": "argparse._StoreAction",
      "const": "null",
      "help": "Output format (default text)"
    }
  ],
  "exclusive_groups": []
}
```

## Usage

usage: sldb edges states-check [-h] --since SINCE [--until UNTIL] [--store STORE] [--pythonpath PYTHONPATH] [--format {text,json,yaml}]
