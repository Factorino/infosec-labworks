import re
from typing import ClassVar, Self, override

from infosec.domain.errors.base import ValidationError
from infosec.domain.value_objects.base import ValueObject, value_object


@value_object
class Username(ValueObject):
    _FIELD_NAME: ClassVar[str] = "username"
    _MIN_LENGTH: ClassVar[int] = 3
    _MAX_LENGTH: ClassVar[int] = 30
    _ADMIN_USERNAME: ClassVar[str] = "ADMIN"
    _USERNAME_FMT: ClassVar[re.Pattern[str]] = re.compile(r"^[a-zA-Z0-9_-]+$")

    value: str

    def __post_init__(self) -> None:
        self._validate()

    @classmethod
    def from_raw(cls, value: str) -> Self:
        instance: Self = cls.__new__(cls)
        instance._set("value", value.strip())
        return instance

    @classmethod
    def admin(cls) -> Self:
        return cls.from_raw(cls._ADMIN_USERNAME)

    def _validate(self) -> None:
        stripped: str = self.value.strip()

        if not stripped:
            raise ValidationError(field=self._FIELD_NAME, reason="must not be empty")

        if len(stripped) < self._MIN_LENGTH:
            raise ValidationError(
                field=self._FIELD_NAME,
                reason=f"must be at least {self._MIN_LENGTH} characters long",
            )

        if len(stripped) > self._MAX_LENGTH:
            raise ValidationError(
                field=self._FIELD_NAME,
                reason=f"must not exceed {self._MAX_LENGTH} characters",
            )

        if stripped.upper() == self._ADMIN_USERNAME:
            raise ValidationError(
                field=self._FIELD_NAME,
                reason=f"'{self._ADMIN_USERNAME}' is a reserved system username",
            )

        if not self._USERNAME_FMT.match(stripped):
            raise ValidationError(
                field=self._FIELD_NAME,
                reason="may only contain letters, digits, '_' and '-'",
            )

        self._set("value", stripped)

    @override
    def __str__(self) -> str:
        return self.value
