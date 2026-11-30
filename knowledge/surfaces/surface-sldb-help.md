---
sldb:
  by: agent
  at: '2026-11-30T06:17:15Z'
  authority: generated
  via: save_document_payload
id: surface-sldb-help
system: sldb
surface: help
tags:
- system:sldb
- domain:retrieval
- kind:software
- impl:external
- entity:cli_surface
provenance: parser:sldb.cli.parser:build_parser#help; contract-sha256:f69a80d57656b736cbaf6ab20b3819b084c4d76e3c91fa058a97a15920f5fbed
---

# help

## Purpose

Curated first-use guidance. Groups 1 command(s).

## How It Works

Registered under src/sldb/cli/parsers/ as the 'help' subparser. Each command dispatches to its handler over the .sldb store.

## Commands

- sldb help
