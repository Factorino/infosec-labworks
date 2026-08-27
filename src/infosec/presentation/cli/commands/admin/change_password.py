from typing import TYPE_CHECKING, override

from pydantic import BaseModel, ConfigDict

from infosec.application.commands.auth.change_password import (
    ChangePassword,
    ChangePasswordRequest,
)
from infosec.application.interfaces.auth.identity_provider import IIdentityProvider
from infosec.presentation.cli.commands.base import CliCommand


if TYPE_CHECKING:
    from infosec.domain.entities.user import User


class ChangeAdminPasswordRequest(BaseModel):
    model_config = ConfigDict(frozen=True)

    old_password: str
    new_password: str


class ChangeAdminPasswordResponse(BaseModel):
    model_config = ConfigDict(frozen=True)

    username: str


class ChangeAdminPassword(CliCommand[ChangeAdminPasswordRequest, ChangeAdminPasswordResponse]):
    def __init__(
        self,
        change_password: ChangePassword,
        identity_provider: IIdentityProvider,
    ) -> None:
        self._change_password: ChangePassword = change_password
        self._idp: IIdentityProvider = identity_provider

    @override
    async def execute(self, request: ChangeAdminPasswordRequest) -> ChangeAdminPasswordResponse:
        admin: User = await self._idp.get_current_user()

        await self._change_password.execute(
            ChangePasswordRequest(
                user_id=admin.id,
                old_password=request.old_password,
                new_password=request.new_password,
            )
        )

        return ChangeAdminPasswordResponse(username=admin.username.value)
