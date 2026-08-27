from collections.abc import Mapping
from types import MappingProxyType
from typing import Final

from rich.theme import Theme


_STYLES: Final[Mapping[str, str]] = MappingProxyType(
    {
        "success": "bold green",
        "warning": "bold yellow",
        "failure": "bold red",
        "info": "cyan",
        "hint": "dim italic",
        "step": "bold cyan",
        "heading": "bold",
        "label": "dim",
        "value": "default",
        "path": "italic cyan",
        "count": "magenta",
        "moment": "dim",
        "vault.absent": "yellow",
        "vault.locked": "green",
        "vault.unlocked": "bold yellow",
        "vault.stale": "bold red",
        "api.running": "bold green",
        "api.stopped": "dim",
        "user.active": "green",
        "user.pending": "yellow",
        "user.blocked": "red",
        "role.admin": "bold magenta",
        "role.user": "default",
    }
)

THEME: Final[Theme] = Theme(dict(_STYLES))
