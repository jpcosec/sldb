"""Reexport of `sldb.core.rules_language.predicate_terms`: the parser lives in the core layer.

Kept so the existing imports from `sldb.store.graph.language.predicate_terms` keep working;
new code should import from `sldb.core.rules_language.predicate_terms`.
"""

from sldb.core.rules_language.predicate_terms import *  # noqa: F401,F403
from sldb.core.rules_language.predicate_terms import __all__  # noqa: F401
