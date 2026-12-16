"""The error an address that parses but names nothing the store has raises."""

from sldb.store.address_error import AddressError


class AddressNotFound(AddressError, LookupError):
    """A well-formed address whose store, model, field, document, value or section is missing."""

    def __init__(self, address: object, missing: str) -> None:
        super().__init__(address, f"the store has no {missing}")
        self.missing = missing
