"""What one command may leave in the resident's process and the next must not see.

A one-shot CLI process starts each command from the same state; the resident puts back, before
each command, what it took after warming up: the warning filters (and the "already shown"
registries, so a warning prints again as it would in a new process), the listeners findings are
routed to (`sldb.core.finding_route`), the alerts the sldb CLI keeps for its envelope, the
`--actor` of the process and the actors in force (`sldb.stores.documents.actor`), the `sldb` logger's handlers and level, and sldb's
per-operation stat memo (`runtime_cache_signature.forget`).
"""

from __future__ import annotations

import logging
import sys
import warnings


class ProcessState:
    def __init__(self) -> None:
        from sldb.stores.documents import actor
        from sldb.core import finding_route

        self.filters = list(warnings.filters)
        self.listeners = list(finding_route._LISTENERS)
        self.actor = (list(actor._SET), list(actor._ACTING))
        logger = logging.getLogger("sldb")
        self.logger = (list(logger.handlers), logger.level)

    def restore(self) -> None:
        from sldb.stores.documents import actor
        from sldb.core import finding_route
        from sldb.store.runtime_cache_signature import forget

        warnings.filters[:] = self.filters
        _forget_shown_warnings()
        finding_route._LISTENERS[:] = self.listeners
        actor._SET[:], actor._ACTING[:] = self.actor[0], self.actor[1]
        self._restore_logger()
        forget(None)

    def _restore_logger(self) -> None:
        logger = logging.getLogger("sldb")
        logger.handlers[:] = self.logger[0]
        logger.setLevel(self.logger[1])
        sink = sys.modules.get("sldb.cli.alert_sink")
        if sink is not None:
            sink.forget()


def _forget_shown_warnings() -> None:
    """Empty every registry of warnings already shown, so a "default" or "once" warning prints
    in this command as it would in a new process."""
    if hasattr(warnings, "onceregistry"):
        warnings.onceregistry.clear()
    for module in list(sys.modules.values()):
        registry = getattr(module, "__warningregistry__", None)
        if isinstance(registry, dict):
            registry.clear()
