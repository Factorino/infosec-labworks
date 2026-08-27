from typing import Final

from pydantic import BaseModel, ConfigDict


class AboutInfo(BaseModel):
    model_config = ConfigDict(frozen=True)

    app_name: str
    full_name: str
    subtitle: str
    author: str
    group: str
    lab: str
    variant_number: int
    password_rule: str
    cipher_note: str
    hash_note: str
    auth_note: str
    storage_note: str


ABOUT: Final[AboutInfo] = AboutInfo(
    app_name="infosec",
    full_name="infosec — система контроля доступа",
    subtitle="Парольная аутентификация и разграничение полномочий",
    author="Масенькин Максим Сергеевич",
    group="ПИбд-41",
    lab="ИБ №1 — парольная аутентификация и разграничение полномочий",
    variant_number=20,
    password_rule="Наличие букв и знаков препинания",  # noqa: S106 — a rule description
    cipher_note="DES в режиме OFB, без добавления случайного значения к ключу",
    hash_note="MD5",
    auth_note="Сессионная (заголовок X-Session-ID), серверная проверка хэшей",
    storage_note=(
        "Учётные данные хранятся в зашифрованном файле-хранилище; пароли — "
        "в форме хэш-кода. На время работы программы хранилище расшифровывается "
        "во временный файл, который затирается при завершении."
    ),
)
