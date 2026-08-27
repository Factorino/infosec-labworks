from enum import StrEnum, auto


class StatusCode(StrEnum):
    APP_ERROR = auto()

    DOMAIN_ERROR = auto()
    VALIDATION_ERROR = auto()
    INVALID_STATUS_TRANSITION_ERROR = auto()
