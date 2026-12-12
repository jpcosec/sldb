"""Reexport of `sldb.core.rules_language.predicate_cursor`: the parser lives in the core layer.

Kept so the existing imports from `sldb.store.graph.language.predicate_cursor` keep working;
new code should import from `sldb.core.rules_language.predicate_cursor`.
"""

from sldb.core.rules_language.predicate_cursor import *  # noqa: F401,F403
from sldb.core.rules_language.predicate_cursor import __all__  # noqa: F401
