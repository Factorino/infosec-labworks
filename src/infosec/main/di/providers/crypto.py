from dishka import BaseScope, Provider, Scope, provide

from infosec.infrastructure.crypto.des_cipher import DesOfbCipher
from infosec.infrastructure.crypto.key_deriver import Md5KeyDeriver
from infosec.infrastructure.interfaces.crypto.cipher import ICipher
from infosec.infrastructure.interfaces.crypto.key_deriver import IKeyDeriver


class CryptoProvider(Provider):
    scope: BaseScope | None = Scope.APP

    @provide
    def cipher(self) -> ICipher:
        return DesOfbCipher()

    @provide
    def key_deriver(self, cipher: ICipher) -> IKeyDeriver:
        # Key length stays the cipher's business; the deriver just truncates.
        return Md5KeyDeriver(key_size=cipher.key_size)
