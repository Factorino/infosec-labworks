from typing import Annotated

from dishka import FromDishka
from dishka.integrations.fastapi import DishkaRoute
from fastapi import APIRouter, Body, Depends, status

from infosec.application.commands.auth.change_password import (
    ChangePassword,
    ChangePasswordData,
    ChangePasswordRequest,
)
from infosec.application.commands.auth.change_password_with_token import (
    ChangePasswordWithToken,
    ChangePasswordWithTokenRequest,
    ChangePasswordWithTokenResponse,
)
from infosec.application.commands.auth.login_user import (
    LoginUser,
    LoginUserRequest,
    LoginUserResponse,
)
from infosec.application.commands.auth.logout_user import LogoutUser, LogoutUserRequest
from infosec.application.interfaces.auth.session_provider import SessionId
from infosec.domain.entities.user import UserId
from infosec.presentation.api.dependencies import get_current_user_session_id


router = APIRouter(prefix="/auth", tags=["Auth"], route_class=DishkaRoute)


@router.post("/login", status_code=status.HTTP_200_OK)
async def login(
    request: LoginUserRequest,
    interactor: FromDishka[LoginUser],
) -> LoginUserResponse:
    return await interactor.execute(request)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(
    interactor: FromDishka[LogoutUser],
    session_id: Annotated[SessionId, Depends(get_current_user_session_id)],
) -> None:
    await interactor.execute(LogoutUserRequest(session_id=session_id))


@router.post("/change-password/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def change_password(
    user_id: UserId,
    data: Annotated[ChangePasswordData, Body()],
    interactor: FromDishka[ChangePassword],
    _session_id: Annotated[SessionId, Depends(get_current_user_session_id)],
) -> None:
    await interactor.execute(ChangePasswordRequest(user_id=user_id, **data.model_dump()))


@router.post("/change-password-with-token", status_code=status.HTTP_200_OK)
async def change_password_with_token(
    request: ChangePasswordWithTokenRequest,
    interactor: FromDishka[ChangePasswordWithToken],
) -> ChangePasswordWithTokenResponse:
    return await interactor.execute(request)
