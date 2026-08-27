from typing import ClassVar, NewType

from infosec.domain.errors.base import ValidationError
from infosec.domain.value_objects.base import ValueObject, value_object


Password = NewType("Password", str)
PasswordHash = NewType("PasswordHash", bytes)


@value_object
class PasswordPolicy(ValueObject):
    _MIN_LENGTH_FIELD: ClassVar[str] = "min_length"
    _EXPIRES_MONTHS_FIELD: ClassVar[str] = "expires_months"

    min_length: int = 0
    expires_months: int = 0
    restrictions_enabled: bool = False

    def __post_init__(self) -> None:
        self._validate()

    def _validate(self) -> None:
        if self.min_length < 0:
            raise ValidationError(
                field=self._MIN_LENGTH_FIELD,
                reason="must be zero or greater",
            )
        if self.expires_months < 0:
            raise ValidationError(
                field=self._EXPIRES_MONTHS_FIELD,
                reason="must be zero or greater",
            )
