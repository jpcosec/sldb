"""The rules-language tokenizer and parser, in the core layer.

The evaluator and the graph view stay in `sldb.store.graph.language`; this
package only turns predicate text into its tree, so `sldb.models` can validate
it without importing the store.
"""
