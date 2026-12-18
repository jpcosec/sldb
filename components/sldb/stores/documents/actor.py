"""Reexport of `sldb.store.actor`: who is writing (kept for the existing imports).

`_SET` and `_ACTING` are the same lists, so the resident can save and restore them."""

from sldb.store.actor import _ACTING, _SET, DEFAULT_ACTOR, acting_as, current_actor, set_actor

__all__ = ["DEFAULT_ACTOR", "acting_as", "current_actor", "set_actor"]
