import getpass
import os
import sys
from typing import ClassVar, override

from infosec.infrastructure.errors.crypto import PassphraseRequiredError
from infosec.infrastructure.interfaces.crypto.key_deriver import Passphrase
from infosec.infrastructure.interfaces.vault.passphrase_reader import IPassphraseReader


class EnvOrTtyPassphraseReader(IPassphraseReader):
    _PROMPT: ClassVar[str] = "Парольная фраза хранилища: "

    def __init__(self, env_var: str) -> None:
        self._env_var: str = env_var

    @override
    def read(self) -> Passphrase:
        raw: str = os.environ.get(self._env_var, "")

        if not raw and sys.stdin.isatty():
            raw = getpass.getpass(self._PROMPT)

        if not raw:
            raise PassphraseRequiredError(reason=self._reason())

        return Passphrase(raw)

    def _reason(self) -> str:
        if sys.stdin.isatty():
            return "the prompt was answered with an empty line"
        return f"no terminal to ask on and {self._env_var} is unset"
