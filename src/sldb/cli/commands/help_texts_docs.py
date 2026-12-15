DOCS_HELP = """sldb docs

Document lifecycle commands.

`docs create` renders a new Markdown file from a registered model plus inline YAML/JSON
or a YAML/JSON file, then tracks it. A payload may also be given as one flag per field
of the model (`--<field> <value>`, list fields repeated), alone or over a payload;
`docs create --model M --help` lists M's fields with their defaults and patterns. `docs track` validates and registers an existing
Markdown file. `docs update` re-renders an already tracked doc with new payload data.
`docs recover` resolves `[[links]]` and `[predicate:: [[links]]]`. Predicate axes come
from definitions registered in the selected store. Unregistered predicates use `CUSTOM`.
`docs compose` expands `![[transclusions]]`; `--generated-header` marks the output as
generated, `--check` exits 1 when the `-o` file differs from the composed result, and
`--section X` composes only that section of the source, leaving the rest of the
source document untouched. `docs show` and `docs exists` take `alias:ref`
for a store linked directly as `alias` (`stores add --name`); `docs exists` reads indexes only
and exits 0 ok, 1 missing, 2 ambiguous, 5 link-missing or link-broken.

Examples:
  sldb docs create --model Book -o docs/book.md data.yaml
  sldb docs create --model Book -o docs/book.md --title "My book" --status draft
  sldb docs track docs/book.md --model Book
  sldb docs update my-book '{"title":"Updated"}'
  sldb docs show my-book
  sldb docs exists deskops:task-x --format json
  sldb docs recover my-book --store .sldb --format json
  sldb docs compose my-book -o -
  sldb docs explore compose --source all
"""

MODELS_HELP = """sldb models

Model contract commands.

`models list` shows the registered model names in one store. `models add` expects a
Python import reference in the form `module:ClassName`. The class must be a
`StructuredNLDoc` subclass. Use `--pythonpath` when the module lives in your current
project instead of an installed package.

Examples:
  sldb models list --store .sldb
  sldb models add myapp.docs:Book --store .sldb --pythonpath src
  sldb models update Book --store .sldb --pythonpath src
  sldb models create Book --template book.md --fields fields.yaml --output myapp/models.py
"""
