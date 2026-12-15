from .sldb_store_error import SLDBStoreError


class SLDBStoreNotPreparedError(SLDBStoreError):
    """Raised when a store exists but is not prepared: its layout is not canonical.

    A subclass of `SLDBStoreError`, so existing handlers for the base class keep
    working, while callers that need to tell an unprepared store apart can catch
    this type instead of comparing the message text.
    """
