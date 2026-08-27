from typing import Final


APP_NAME: Final[str] = "infosec"
APP_HELP: Final[str] = (
    "Управление хранилищем учётных данных и сервером «infosec».\n\n"
    "Хранилище зашифровано (DES/OFB, вариант 20) и расшифровывается только на "
    "время работы сервера."
)


GROUP_API: Final[str] = "api"
GROUP_API_HELP: Final[str] = "Запуск, остановка и состояние сервера."

GROUP_DB: Final[str] = "db"
GROUP_DB_HELP: Final[str] = "Шифрование, расшифровка и восстановление хранилища."

GROUP_PASSPHRASE: Final[str] = "passphrase"
GROUP_PASSPHRASE_HELP: Final[str] = "Задание и смена парольной фразы хранилища."

GROUP_ADMIN: Final[str] = "admin"
GROUP_ADMIN_HELP: Final[str] = "Операции с учётной записью администратора."

GROUP_USER: Final[str] = "user"
GROUP_USER_HELP: Final[str] = "Просмотр зарегистрированных пользователей."

GROUP_INFO: Final[str] = "info"
GROUP_INFO_HELP: Final[str] = "Сведения о программе."


OPT_QUIET_HELP: Final[str] = "Не печатать служебные сообщения (полезный вывод сохраняется)."
OPT_NO_COLOR_HELP: Final[str] = "Отключить цвет и оформление."


PROMPT_PASSPHRASE: Final[str] = "Парольная фраза хранилища"
PROMPT_PASSPHRASE_NEW: Final[str] = "Новая парольная фраза"
PROMPT_PASSPHRASE_CURRENT: Final[str] = "Текущая парольная фраза"
PROMPT_CONFIRM_SUFFIX: Final[str] = " (повторите)"

PROMPT_PASSWORD_OLD: Final[str] = "Текущий пароль"
PROMPT_PASSWORD_NEW: Final[str] = "Новый пароль"


MSG_PASSPHRASE_REFUSED: Final[str] = "Ввод парольной фразы отменён — работа завершена."
MSG_PASSPHRASE_MISMATCH: Final[str] = "Повтор не совпадает с введённым значением."
MSG_INTERRUPTED: Final[str] = "Прервано пользователем."


TITLE_ABOUT: Final[str] = "О программе"

LABEL_LAB: Final[str] = "Лабораторная работа"
LABEL_AUTHOR: Final[str] = "Автор"
LABEL_GROUP: Final[str] = "Группа"
LABEL_VARIANT: Final[str] = "Вариант"
LABEL_PASSWORD_RULE: Final[str] = "Ограничение на пароль"
LABEL_CIPHER: Final[str] = "Шифрование файла"
LABEL_HASH: Final[str] = "Хеширование пароля"
LABEL_AUTH: Final[str] = "Аутентификация"

VALUE_NONE: Final[str] = "—"

TITLE_DOCTOR: Final[str] = "Состояние системы"

LABEL_STATE: Final[str] = "Состояние"
LABEL_VAULT_FILE: Final[str] = "Файл хранилища"
LABEL_SIZE: Final[str] = "Размер"
LABEL_MODIFIED: Final[str] = "Изменён"
LABEL_WORKING_COPY: Final[str] = "Рабочая копия"
LABEL_OWNER: Final[str] = "Владелец"
LABEL_UNLOCKED_AT: Final[str] = "Расшифровано"
LABEL_SERVER: Final[str] = "Сервер"
LABEL_PID: Final[str] = "PID"
LABEL_UPTIME: Final[str] = "Работает"
LABEL_ENDPOINT: Final[str] = "Адрес"
LABEL_STORE: Final[str] = "Хранилище"
LABEL_LOG_FILE: Final[str] = "Журнал"
LABEL_RUNTIME_DIR: Final[str] = "Каталог расшифровки"
LABEL_DRIVER: Final[str] = "Драйвер БД"

COL_USERNAME: Final[str] = "Имя"
COL_ROLE: Final[str] = "Роль"
COL_STATUS: Final[str] = "Состояние"
COL_RESTRICTIONS: Final[str] = "Огранич."
COL_MIN_LENGTH: Final[str] = "Мин. длина"
COL_EXPIRES: Final[str] = "Срок"
COL_PASSWORD_CHANGED: Final[str] = "Пароль изменён"

VALUE_YES: Final[str] = "да"
VALUE_NO: Final[str] = "нет"
VALUE_RUNNING: Final[str] = "запущен"
VALUE_STOPPED: Final[str] = "остановлен"
VALUE_UNOWNED: Final[str] = "без владельца"
VALUE_FOREVER: Final[str] = "бессрочно"


MSG_STORE_CREATED: Final[str] = (
    "Хранилище создано. В нём одна учётная запись ADMIN с пустым паролем."
)
HINT_STORE_CREATED: Final[str] = "Файл: {path}"
MSG_PASSPHRASE_CHANGED: Final[str] = "Парольная фраза изменена, данные сохранены ({path})."

MSG_VAULT_UNLOCKED: Final[str] = "Хранилище расшифровано: {path}"
HINT_VAULT_UNLOCKED: Final[str] = (
    "Рабочая копия оставлена открытой — закройте её командой `infosec db lock`."
)
MSG_VAULT_LOCKED: Final[str] = "Хранилище зашифровано, рабочая копия стёрта ({path})."
MSG_MIGRATED: Final[str] = "Схема обновлена, текущая ревизия: {revision}."

MSG_RECOVER_DISCARDED: Final[str] = "Осиротевшая копия уничтожена: {path}"
MSG_RECOVER_KEPT: Final[str] = "Осиротевшая копия зашифрована обратно в хранилище."

MSG_API_STARTED: Final[str] = "Сервер запущен (pid {pid}), слушает http://{host}:{port}"
HINT_API_LOGS: Final[str] = "Журнал: {path}"
MSG_API_STOPPED: Final[str] = "Сервер остановлен (pid {pid})."
MSG_API_RESTARTED: Final[str] = "Сервер перезапущен (pid {pid})."
MSG_API_WAS_DOWN: Final[str] = "Сервер не был запущен — выполняется обычный старт."
MSG_VAULT_NOT_SEALED: Final[str] = (
    "Сервер не успел зашифровать хранилище — расшифрованная копия осталась на диске."
)
HINT_RECOVER: Final[str] = "Выполните `infosec db recover`."

MSG_PASSWORD_CHANGED: Final[str] = "Пароль пользователя {username} изменён."
MSG_USERS_TOTAL: Final[str] = "Всего учётных записей: {total}"


OPT_MIGRATE_HELP: Final[str] = "Применить миграции сразу после расшифровки."
OPT_DISCARD_HELP: Final[str] = "Уничтожить копию вместо возврата её в хранилище."
OPT_LINES_HELP: Final[str] = "Сколько последних строк журнала показать."
OPT_PAGE_HELP: Final[str] = "Номер страницы."
OPT_PAGE_SIZE_HELP: Final[str] = "Размер страницы."

CMD_PASSPHRASE_SET_HELP: Final[str] = "Создать хранилище и задать парольную фразу (первый запуск)."
CMD_PASSPHRASE_CHANGE_HELP: Final[str] = "Сменить парольную фразу, сохранив все учётные записи."
CMD_DB_STATUS_HELP: Final[str] = "Показать состояние хранилища."
CMD_DB_UNLOCK_HELP: Final[str] = "Расшифровать хранилище и оставить его открытым."
CMD_DB_LOCK_HELP: Final[str] = "Зашифровать рабочую копию обратно и стереть её."
CMD_DB_MIGRATE_HELP: Final[str] = (
    "Обновить схему БД: расшифровать, применить миграции, зашифровать."
)
CMD_DB_RECOVER_HELP: Final[str] = (
    "Разобраться с расшифрованной копией, пережившей аварийную остановку."
)
CMD_API_START_HELP: Final[str] = "Проверить парольную фразу и запустить сервер в фоне."
CMD_API_STOP_HELP: Final[str] = "Остановить сервер; хранилище зашифруется при его завершении."
CMD_API_RESTART_HELP: Final[str] = "Остановить и снова запустить сервер."
CMD_API_STATUS_HELP: Final[str] = "Показать состояние сервера и хранилища."
CMD_API_LOGS_HELP: Final[str] = "Показать журнал сервера."
CMD_ADMIN_CHANGE_PASSWORD_HELP: Final[str] = (
    "Сменить пароль администратора (требуется текущий пароль)."
)
CMD_USER_LIST_HELP: Final[str] = "Список пользователей и установленных для них параметров."
CMD_ABOUT_HELP: Final[str] = "Автор программы и выданное индивидуальное задание."
CMD_DOCTOR_HELP: Final[str] = "Сводка: хранилище, сервер, пути и параметры варианта."
