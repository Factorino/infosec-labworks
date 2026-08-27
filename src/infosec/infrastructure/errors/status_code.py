from enum import StrEnum, auto


class StatusCode(StrEnum):
    INFRASTRUCTURE_ERROR = auto()

    CRYPTO_ERROR = auto()
    INVALID_PASSPHRASE_ERROR = auto()
    PASSPHRASE_REQUIRED_ERROR = auto()
    KEY_DERIVATION_ERROR = auto()

    VAULT_ERROR = auto()
    VAULT_NOT_FOUND_ERROR = auto()
    VAULT_ALREADY_EXISTS_ERROR = auto()
    VAULT_CORRUPTED_ERROR = auto()
    VAULT_LOCKED_ERROR = auto()
    VAULT_ALREADY_UNLOCKED_ERROR = auto()
    STALE_RUNTIME_ERROR = auto()

    PROCESS_ERROR = auto()
    API_ALREADY_RUNNING_ERROR = auto()
    API_NOT_RUNNING_ERROR = auto()
    API_START_FAILED_ERROR = auto()
    API_STOP_FAILED_ERROR = auto()
