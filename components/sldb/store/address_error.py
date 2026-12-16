"""The error a malformed or unresolvable address raises: it always names the address."""


class AddressError(ValueError):
    """An address that does not parse, or that names nothing the store has."""

    def __init__(self, address: object, reason: str) -> None:
        super().__init__(f"invalid address {address!r}: {reason}")
        self.address = address
        self.reason = reason
