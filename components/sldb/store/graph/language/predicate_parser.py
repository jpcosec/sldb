"""Reexport of `sldb.core.rules_language.predicate_parser`: the parser lives in the core layer.

Kept so the existing imports from `sldb.store.graph.language.predicate_parser` keep working;
new code should import from `sldb.core.rules_language.predicate_parser`.
"""

from sldb.core.rules_language.predicate_parser import *  # noqa: F401,F403
from sldb.core.rules_language.predicate_parser import __all__  # noqa: F401
