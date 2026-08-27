from dataclasses import field
from typing import ClassVar

from infosec.domain.errors.base import error
from infosec.infrastructure.errors.base import InfrastructureError
from infosec.infrastructure.errors.status_code import StatusCode


@error
class CryptoError(InfrastructureError):
    code: ClassVar[str] = StatusCode.CRYPTO_ERROR
    msg: str = "A cryptographic error occurred"


@error
class InvalidPassphraseError(CryptoError):
    code: ClassVar[str] = StatusCode.INVALID_PASSPHRASE_ERROR
    msg: str = "Passphrase is invalid: {reason}"

    reason: str = field(default="the vault could not be decrypted", kw_only=True)


@error
class PassphraseRequiredError(CryptoError):
    code: ClassVar[str] = StatusCode.PASSPHRASE_REQUIRED_ERROR
    msg: str = "Passphrase is required: {reason}"

    reason: str = field(default="none was provided", kw_only=True)


@error
class KeyDerivationError(CryptoError):
    code: ClassVar[str] = StatusCode.KEY_DERIVATION_ERROR
    msg: str = "Failed to derive a cipher key: {reason}"

    reason: str = field(default="the passphrase is unusable", kw_only=True)
