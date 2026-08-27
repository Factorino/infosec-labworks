from collections.abc import Callable, Coroutine
from functools import wraps
import re
from typing import Any, Final, NoReturn

from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from infosec.application.errors.base import (
    AlreadyExistsError,
    NotFoundError,
    OperationFailedError,
)
from infosec.domain.errors.base import ValidationError
from infosec.infrastructure.database.models.base import BaseORM


__all__: list[str] = ["handle_sqlalchemy_error", "handle_sqlalchemy_errors"]


_KNOWN_TABLE_NAMES: tuple[str, ...] = tuple(BaseORM.metadata.tables.keys())
_TABLE_NAME_PATTERN: re.Pattern[str] | None = (
    re.compile("|".join(re.escape(name) for name in _KNOWN_TABLE_NAMES))
    if _KNOWN_TABLE_NAMES
    else None
)

_FK_VALUE_PATTERN: re.Pattern[str] = re.compile(r"=\(([^)]*)\)\s*is not present")

_UNKNOWN_ENTITY: str = "Resource"
_UNKNOWN_UID: str = "unknown"


def _extract_table_name(exception: IntegrityError) -> str | None:
    diag: str | None = getattr(exception.orig, "diag", None)
    table_name: str | None = getattr(diag, "table_name", None) if diag is not None else None
    if table_name:
        return table_name

    if _TABLE_NAME_PATTERN is None:
        return None

    match: re.Match[str] | None = _TABLE_NAME_PATTERN.search(str(exception.orig))
    return match.group(0) if match else None


def _entity_name(exception: IntegrityError) -> str:
    table_name: str | None = _extract_table_name(exception)
    if table_name is None:
        return _UNKNOWN_ENTITY

    singular: str = table_name.removesuffix("s")
    return singular.capitalize()


def _extract_fk_value(orig_error: str) -> str:
    match: re.Match[str] | None = _FK_VALUE_PATTERN.search(orig_error)
    return match.group(1) if match else _UNKNOWN_UID


_UNIQUE_MARKERS: Final[tuple[str, ...]] = ("uq_", "pk_", "unique constraint failed")
_FK_MARKERS: Final[tuple[str, ...]] = ("fk_", "foreign key constraint failed")
_CHECK_MARKERS: Final[tuple[str, ...]] = ("ck_", "check constraint failed")


def _matches(orig_error: str, markers: tuple[str, ...]) -> bool:
    return any(marker in orig_error for marker in markers)


def handle_sqlalchemy_error(exception: SQLAlchemyError) -> NoReturn:
    if isinstance(exception, IntegrityError):
        orig_error: str = str(exception.orig).lower()
        entity: str = _entity_name(exception)

        if _matches(orig_error, _UNIQUE_MARKERS):
            raise AlreadyExistsError(entity=entity) from exception

        if _matches(orig_error, _FK_MARKERS):
            fk_value: str = _extract_fk_value(orig_error)
            raise NotFoundError(entity=entity, uid=fk_value) from exception

        if _matches(orig_error, _CHECK_MARKERS):
            raise ValidationError(
                field=entity,
                reason="violates a database constraint",
            ) from exception

    raise OperationFailedError from exception


def handle_sqlalchemy_errors[**P, R](
    wrapped: Callable[P, Coroutine[Any, Any, R]],
) -> Callable[P, Coroutine[Any, Any, R]]:
    @wraps(wrapped)
    async def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        try:
            return await wrapped(*args, **kwargs)
        except SQLAlchemyError as e:
            handle_sqlalchemy_error(e)

    return wrapper
