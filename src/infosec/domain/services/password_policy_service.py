import re
import string
from typing import ClassVar

from infosec.domain.errors.base import ValidationError
from infosec.domain.value_objects.password import Password, PasswordPolicy


class PasswordPolicyService:
    # Variant 20 asks for "letters" without narrowing the alphabet, so Latin and
    # Cyrillic both count. Mirrored client-side in entities/user/lib.
    _LETTERS: ClassVar[re.Pattern[str]] = re.compile(r"[a-zA-Zа-яА-ЯёЁ]")
    _PUNCTUATION: ClassVar[re.Pattern[str]] = re.compile(rf"[{re.escape(string.punctuation)}]")

    _FIELD_NAME: ClassVar[str] = "password"

    _ERR_NO_LETTERS: ClassVar[str] = "at least one letter"
    _ERR_NO_PUNCTUATION: ClassVar[str] = "at least one punctuation character"

    def validate(self, password: Password, policy: PasswordPolicy) -> None:
        self._validate_min_length(password, policy)

        if not policy.restrictions_enabled:
            return

        self._validate_restrictions(password)

    def _validate_min_length(self, password: Password, policy: PasswordPolicy) -> None:
        if len(password) < policy.min_length:
            raise ValidationError(
                field=self._FIELD_NAME,
                reason=f"must be at least {policy.min_length} characters long",
            )

    def _validate_restrictions(self, password: Password) -> None:
        errors: list[str] = []

        if not self._LETTERS.search(password):
            errors.append(self._ERR_NO_LETTERS)
        if not self._PUNCTUATION.search(password):
            errors.append(self._ERR_NO_PUNCTUATION)

        if errors:
            raise ValidationError(
                field=self._FIELD_NAME,
                reason=f"must contain: {', '.join(errors)}",
            )
