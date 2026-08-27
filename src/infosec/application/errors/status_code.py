from enum import StrEnum, auto


class StatusCode(StrEnum):
    APPLICATION_ERROR = auto()
    NOT_FOUND_ERROR = auto()
    ALREADY_EXISTS_ERROR = auto()
    OPERATION_FAILED_ERROR = auto()
    UNEXPECTED_ERROR = auto()

    AUTHENTICATION_ERROR = auto()
    INVALID_CREDENTIALS_ERROR = auto()
    USER_BLOCKED_ERROR = auto()
    INVALID_SESSION_ERROR = auto()
    SESSION_EXPIRED_ERROR = auto()
    INVALID_TOKEN_ERROR = auto()
    TOKEN_EXPIRED_ERROR = auto()
    PASSWORD_CHANGE_REQUIRED_ERROR = auto()
    TOO_MANY_ATTEMPTS_ERROR = auto()
    ACCESS_DENIED_ERROR = auto()
