# `sldb --extension`: verbs a consumer registers on the CLI

The CLI counterpart of [`sldb mcp --extension`](mcp.md#extension-point). Where an MCP
extension registers tools on the MCP server, a CLI extension registers **verbs** —
top-level commands — on `sldb` itself, so a consumer package does not need a parallel
CLI of its own: `sldb <verb>` runs the verb the package registered.

```console
sldb --extension my_package.cli:register saludar --nombre Ana
```

`--extension MODULE:FUNCTION` is global, leading and repeatable (the `=` form,
`--extension=MODULE:FUNCTION`, is accepted too). Like the global `--actor`, it is taken
off the arguments before parsing, because the extension's verbs must exist in the
parser before the verb itself is parsed. The same loading is available
programmatically as `build_parser(extensions=[...])`.

## The contract

An extension is one callable, `register(verbs)`, that adds verbs to a
`sldb.cli.extension.VerbRegistry`. `handler(args)` receives the parsed namespace —
`args.command` names the verb, as for a built-in command — and returns the exit code.
`configure(parser)` receives the verb's own `ArgumentParser` and declares its
arguments; a verb may also add nested subparsers there.

```python
def register(verbs):
    def saludar(args):
        print(f"hola {args.nombre}")
        return 0

    verbs.add(
        "saludar",
        saludar,
        help="Saluda a alguien.",
        configure=lambda p: p.add_argument("--nombre", required=True),
    )
```

- The registry is built **once per run** and feeds both the parser and the
  dispatcher's handlers, so `register` runs exactly once and the verb in `--help` is
  the verb that runs.
- `--help` lists every registered verb (top level and per verb):
  `sldb --extension my_package.cli:register --help` and
  `sldb --extension my_package.cli:register saludar --help`.
- A verb name a built-in command already owns, a name two extensions claim, a
  non-callable handler, or a spec that is not `module:function` with an existing
  callable is refused with exit code 2 before anything runs.

## Taxonomy

Extension verbs are the consumer's operations, not sldb's: the command taxonomy
([`command-taxonomy.md`](command-taxonomy.md), checked by `test/project/test_command_taxonomy.py`)
compares the document with the **built-in** parser, built without extensions, so a
consumer's verbs never appear there and never break that check. sldb only guarantees
the mechanism — registration, parsing, `--help` and dispatch — never a verb's meaning.
