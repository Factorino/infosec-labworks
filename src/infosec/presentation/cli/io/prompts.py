import os
from typing import ClassVar, override

from rich.prompt import Confirm, Prompt

from infosec.domain.errors.base import ValidationError
from infosec.infrastructure.errors.crypto import PassphraseRequiredError
from infosec.infrastructure.interfaces.crypto.key_deriver import Passphrase
from infosec.infrastructure.interfaces.vault.passphrase_reader import IPassphraseReader
from infosec.presentation.cli import constants
from infosec.presentation.cli.console import ErrConsole


class Prompter:
    _CONFIRM_ATTEMPTS: ClassVar[int] = 3

    def __init__(self, err_console: ErrConsole) -> None:
        self._err: ErrConsole = err_console

    def passphrase(self, prompt: str = constants.PROMPT_PASSPHRASE) -> Passphrase:
        value: str = self._secret(prompt)
        if not value:
            # p.15: refusing to type it ends the program just like a wrong one.
            raise PassphraseRequiredError(reason="the prompt was answered with an empty line")
        return Passphrase(value)

    def new_passphrase(self, prompt: str = constants.PROMPT_PASSPHRASE_NEW) -> Passphrase:
        return Passphrase(self._confirmed(prompt, field="passphrase", allow_empty=False))

    def new_password(self, prompt: str = constants.PROMPT_PASSWORD_NEW) -> str:
        # An empty password is fine by p.3 — that is what a new account has.
        return self._confirmed(prompt, field="password", allow_empty=True)

    def password(self, prompt: str = constants.PROMPT_PASSWORD_OLD) -> str:
        return self._secret(prompt)

    def confirm(self, question: str, default: bool = False) -> bool:
        return Confirm.ask(question, console=self._err, default=default)

    def _secret(self, prompt: str) -> str:
        try:
            return Prompt.ask(prompt, console=self._err, password=True)
        except EOFError as e:
            # Nothing to read from — counts as a refusal.
            raise PassphraseRequiredError(
                reason="there was nothing to read the answer from"
            ) from e

    def _confirmed(self, prompt: str, field: str, allow_empty: bool) -> str:
        for _ in range(self._CONFIRM_ATTEMPTS):
            value: str = self._secret(prompt)
            if not value and not allow_empty:
                raise PassphraseRequiredError(reason="the prompt was answered with an empty line")

            if value == self._secret(prompt + constants.PROMPT_CONFIRM_SUFFIX):
                return value

            self._err.print(f"[warning]{constants.MSG_PASSPHRASE_MISMATCH}[/warning]")

        raise ValidationError(
            field=field,
            reason=f"confirmation did not match after {self._CONFIRM_ATTEMPTS} attempts",
        )


class PromptingPassphraseReader(IPassphraseReader):
    def __init__(self, prompter: Prompter, env_var: str) -> None:
        self._prompter: Prompter = prompter
        self._env_var: str = env_var

    @override
    def read(self) -> Passphrase:
        raw: str = os.environ.get(self._env_var, "")
        if raw:
            return Passphrase(raw)
        return self._prompter.passphrase()
