"""Safe YAML loading that refuses a key given twice.

The loader lives in `sldb.notations.unique_yaml`, which `models` and `notations`
already import; this module re-exports it so existing `selfdoc` callers keep
importing it from here.
"""

from __future__ import annotations

from sldb.notations.unique_yaml import UniqueKeyLoader  # noqa: F401
