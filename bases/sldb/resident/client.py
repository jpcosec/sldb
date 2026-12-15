"""The thin client (``sldb.resident.client``): re-export of the port in ``sldb.ports``.

The client lives in the lowest layer so a component (`sldb.api`) can expose it without
importing this base; this module keeps the historical import path working.
"""

from __future__ import annotations

from sldb.ports.resident_client import DISABLE_ENV, disabled, forward

__all__ = ["DISABLE_ENV", "disabled", "forward"]
