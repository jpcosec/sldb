"""`translate` for the primitives: the component translation, as a usage refusal.

The translation itself lives in `sldb.api.change_translation` (a component, so
`serve` shares it); here a malformed request becomes the envelope's `usage`.
"""

from __future__ import annotations

from typing import Any

from sldb.api.change_translation import ChangeUsageError
from sldb.api.change_translation import translate as _translate

from .envelope import usage


def translate(ctx: Any, changes: Any) -> list[dict[str, Any]]:
    """Every requested change as a batch change `apply_batch` takes."""
    try:
        return _translate(ctx.store_path, changes)
    except ChangeUsageError as error:
        raise usage(str(error)) from error
