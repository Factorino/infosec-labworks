from collections.abc import Mapping
from types import MappingProxyType
from typing import Any, Final

from fastapi import Request, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from infosec.application.errors.auth import (
    AccessDeniedError,
    AuthenticationError,
    InvalidCredentialsError,
    InvalidSessionError,
    InvalidTokenError,
    PasswordChangeRequiredError,
    SessionExpiredError,
    TokenExpiredError,
    TooManyAttemptsError,
    UserBlockedError,
)
from infosec.application.errors.base import (
    AlreadyExistsError,
    NotFoundError,
    OperationFailedError,
    UnexpectedError,
)
from infosec.domain.errors.base import AppError, DomainError, ValidationError
from infosec.infrastructure.errors.base import InfrastructureError


_ERROR_STATUS_CODE: Final[Mapping[type[AppError], int]] = MappingProxyType(
    {
        ValidationError: status.HTTP_400_BAD_REQUEST,
        DomainError: status.HTTP_400_BAD_REQUEST,
        InvalidCredentialsError: status.HTTP_401_UNAUTHORIZED,
        UserBlockedError: status.HTTP_403_FORBIDDEN,
        InvalidSessionError: status.HTTP_401_UNAUTHORIZED,
        SessionExpiredError: status.HTTP_401_UNAUTHORIZED,
        InvalidTokenError: status.HTTP_401_UNAUTHORIZED,
        TokenExpiredError: status.HTTP_401_UNAUTHORIZED,
        TooManyAttemptsError: status.HTTP_429_TOO_MANY_REQUESTS,
        PasswordChangeRequiredError: status.HTTP_403_FORBIDDEN,
        AuthenticationError: status.HTTP_401_UNAUTHORIZED,
        AccessDeniedError: status.HTTP_403_FORBIDDEN,
        NotFoundError: status.HTTP_404_NOT_FOUND,
        AlreadyExistsError: status.HTTP_409_CONFLICT,
        OperationFailedError: status.HTTP_500_INTERNAL_SERVER_ERROR,
        UnexpectedError: status.HTTP_500_INTERNAL_SERVER_ERROR,
        InfrastructureError: status.HTTP_500_INTERNAL_SERVER_ERROR,
        AppError: status.HTTP_500_INTERNAL_SERVER_ERROR,
    }
)


class ErrorResponse(BaseModel):
    status_code: int
    error_type: str
    message: str
    detail: dict[str, Any] = {}


def _get_error_status_code(exception: AppError) -> int:
    for cls in type(exception).mro():
        if cls in _ERROR_STATUS_CODE:
            return _ERROR_STATUS_CODE[cls]
    return status.HTTP_500_INTERNAL_SERVER_ERROR


def _get_error_type(exception: AppError) -> str:
    return type(exception).__qualname__


def _get_error_message(exception: AppError) -> str:
    return str(exception) if exception.args else f"{type(exception).__name__}: no message provided"


def _get_error_detail(exception: AppError) -> dict[str, Any]:
    return exception.context


async def app_error_handler(_request: Request, exception: Exception) -> JSONResponse:
    error: AppError = exception if isinstance(exception, AppError) else UnexpectedError()
    error_status_code: int = _get_error_status_code(error)
    error_type: str = _get_error_type(error)
    error_message: str = _get_error_message(error)
    error_detail: dict[str, Any] = _get_error_detail(error)

    error_response: dict[str, Any] = ErrorResponse(
        status_code=error_status_code,
        error_type=error_type,
        message=error_message,
        detail=error_detail,
    ).model_dump(mode="json")

    return JSONResponse(status_code=error_status_code, content=error_response)
