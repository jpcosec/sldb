"""Safe YAML loading that refuses a key given twice.

The loader lives in `sldb.core.unique_yaml` (the lowest layer, so lower
layers may import it without importing `selfdoc`); this module re-exports
it so existing `selfdoc` callers keep importing it from here.
"""

from __future__ import annotations

from sldb.core.unique_yaml import UniqueKeyLoader  # noqa: F401
