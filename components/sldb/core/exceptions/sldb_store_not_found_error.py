from .sldb_store_error import SLDBStoreError


class SLDBStoreNotFoundError(SLDBStoreError):
    """Raised when there is no store where one was expected: it does not exist.

    A subclass of `SLDBStoreError`, so existing handlers for the base class keep
    working, while callers that need to tell a missing store apart can catch
    this type instead of comparing the message text.
    """
