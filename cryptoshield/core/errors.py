"""Shared, user-safe exception types.

Every module raises one of these instead of leaking library internals to the
GUI. The message is always safe to show to an end user.
"""


class ShieldError(Exception):
    """Base class for all CryptoShield errors."""


class InvalidKeyError(ShieldError):
    """The key/password/shift supplied is malformed or unusable."""


class InvalidInputError(ShieldError):
    """The plaintext/ciphertext/file supplied is malformed."""


class IntegrityError(ShieldError):
    """Authentication failed: wrong key OR the data was modified."""
