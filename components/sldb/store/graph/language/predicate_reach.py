"""Reexport of `sldb.core.rules_language.predicate_reach`: the parser lives in the core layer.

Kept so the existing imports from `sldb.store.graph.language.predicate_reach` keep working;
new code should import from `sldb.core.rules_language.predicate_reach`.
"""

from sldb.core.rules_language.predicate_reach import *  # noqa: F401,F403
from sldb.core.rules_language.predicate_reach import __all__  # noqa: F401
