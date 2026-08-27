from dataclasses import field
from typing import ClassVar

from infosec.application.errors.base import ApplicationError
from infosec.application.errors.status_code import StatusCode
from infosec.application.interfaces.auth.reset_token_provider import ResetToken
from infosec.domain.errors.base import error


@error
class AuthenticationError(ApplicationError):
    code: ClassVar[str] = StatusCode.AUTHENTICATION_ERROR
    msg: str = "Authentication failed"


@error
class InvalidCredentialsError(AuthenticationError):
    code: ClassVar[str] = StatusCode.INVALID_CREDENTIALS_ERROR
    msg: str = "Invalid username or password"


@error
class UserBlockedError(AuthenticationError):
    code: ClassVar[str] = StatusCode.USER_BLOCKED_ERROR
    msg: str = "User account is blocked: {reason}"

    reason: str = field(default="access is not permitted", kw_only=True)


@error
class InvalidSessionError(AuthenticationError):
    code: ClassVar[str] = StatusCode.INVALID_SESSION_ERROR
    msg: str = "Session is invalid: {reason}"

    reason: str = field(default="not found", kw_only=True)


@error
class SessionExpiredError(AuthenticationError):
    code: ClassVar[str] = StatusCode.SESSION_EXPIRED_ERROR
    msg: str = "Session has expired"


@error
class InvalidTokenError(AuthenticationError):
    code: ClassVar[str] = StatusCode.INVALID_TOKEN_ERROR
    msg: str = "Token is invalid: {reason}"

    reason: str = field(default="unknown or already used", kw_only=True)


@error
class TokenExpiredError(AuthenticationError):
    code: ClassVar[str] = StatusCode.TOKEN_EXPIRED_ERROR
    msg: str = "Token has expired"


@error
class PasswordChangeRequiredError(AuthenticationError):
    code: ClassVar[str] = StatusCode.PASSWORD_CHANGE_REQUIRED_ERROR
    msg: str = "Password change required"

    token: ResetToken = field(kw_only=True)


@error
class TooManyAttemptsError(AuthenticationError):
    code: ClassVar[str] = StatusCode.TOO_MANY_ATTEMPTS_ERROR
    msg: str = "Too many failed attempts, try again later"


@error
class AccessDeniedError(ApplicationError):
    code: ClassVar[str] = StatusCode.ACCESS_DENIED_ERROR
    msg: str = "Access denied: {reason}"

    reason: str = field(default="operation is not permitted", kw_only=True)
