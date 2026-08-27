from typing import override

from pydantic import BaseModel, ConfigDict

from infosec.main.config.about import AboutInfo
from infosec.presentation.cli.commands.base import CliCommand


class ShowAboutResponse(BaseModel):
    model_config = ConfigDict(frozen=True)

    about: AboutInfo


class ShowAbout(CliCommand[None, ShowAboutResponse]):
    def __init__(self, about: AboutInfo) -> None:
        self._about: AboutInfo = about

    @override
    async def execute(self, request: None = None) -> ShowAboutResponse:
        return ShowAboutResponse(about=self._about)
