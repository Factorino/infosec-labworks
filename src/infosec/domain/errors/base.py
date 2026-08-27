from dataclasses import dataclass, field as dtfield, fields
from functools import cached_property
from typing import Any, ClassVar, dataclass_transform, override

from infosec.domain.errors.status_code import StatusCode


@dataclass_transform(eq_default=False)
def error[ClsT](cls: type[ClsT]) -> type[ClsT]:
    return dataclass(cls, eq=False)


@error
class AppError(Exception):
    _RESERVED_ATTRS: ClassVar[frozenset[str]] = frozenset({"msg", "fmt"})

    code: ClassVar[str] = StatusCode.APP_ERROR
    msg: str = "An error occurred"
    fmt: bool = dtfield(default=True, kw_only=True)

    @override
    def __init_subclass__(cls, **kwargs: object) -> None:
        super().__init_subclass__(**kwargs)
        if "code" not in cls.__dict__:
            raise TypeError(f"{cls.__name__} must define status code")

    def __post_init__(self) -> None:
        self.args = (self.fmt_msg,)

    @cached_property
    def fmt_msg(self) -> str:
        if not self.fmt:
            return self.msg
        return self.msg.format(**self.context)

    @property
    def context(self) -> dict[str, Any]:
        return {
            f.name: getattr(self, f.name)
            for f in fields(self)
            if f.name not in self._RESERVED_ATTRS
        }

    @override
    def __str__(self) -> str:
        return self.fmt_msg


@error
class DomainError(AppError):
    code: ClassVar[str] = StatusCode.DOMAIN_ERROR
    msg: str = "A domain error occurred"


@error
class ValidationError(DomainError, ValueError, TypeError):
    code: ClassVar[str] = StatusCode.VALIDATION_ERROR
    msg: str = "Field '{field}' validation error: {reason}"

    field: str = dtfield(kw_only=True)
    reason: str = dtfield(default="invalid value", kw_only=True)
