"""Reexport of `sldb.core.rules_language.predicate_paths`: the parser lives in the core layer.

Kept so the existing imports from `sldb.store.graph.language.predicate_paths` keep working;
new code should import from `sldb.core.rules_language.predicate_paths`.
"""

from sldb.core.rules_language.predicate_paths import *  # noqa: F401,F403
from sldb.core.rules_language.predicate_paths import __all__  # noqa: F401
