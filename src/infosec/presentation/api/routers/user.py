from typing import Annotated

from dishka import FromDishka
from dishka.integrations.fastapi import DishkaRoute
from fastapi import APIRouter, Body, Depends, status

from infosec.application.commands.user.block import BlockUser, BlockUserRequest
from infosec.application.commands.user.create import (
    CreateUser,
    CreateUserRequest,
    CreateUserResponse,
)
from infosec.application.commands.user.delete import DeleteUser, DeleteUserRequest
from infosec.application.commands.user.unblock import UnblockUser, UnblockUserRequest
from infosec.application.commands.user.update_password_policy import (
    UpdatePasswordPolicy,
    UpdatePasswordPolicyData,
    UpdatePasswordPolicyRequest,
)
from infosec.application.interfaces.auth.session_provider import SessionId
from infosec.application.queries.user.get_by_id import (
    GetUserById,
    GetUserByIdRequest,
    GetUserByIdResponse,
)
from infosec.application.queries.user.get_current import GetCurrentUser, GetCurrentUserResponse
from infosec.application.queries.user.search import (
    SearchUsers,
    SearchUsersRequest,
    SearchUsersResponse,
)
from infosec.domain.entities.user import UserId
from infosec.presentation.api.dependencies import get_current_user_session_id


router = APIRouter(prefix="/users", tags=["Users"], route_class=DishkaRoute)


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_user(
    request: CreateUserRequest,
    interactor: FromDishka[CreateUser],
    _session_id: Annotated[SessionId, Depends(get_current_user_session_id)],
) -> CreateUserResponse:
    return await interactor.execute(request)


@router.get("/me", status_code=status.HTTP_200_OK)
async def get_current_user(
    interactor: FromDishka[GetCurrentUser],
    _session_id: Annotated[SessionId, Depends(get_current_user_session_id)],
) -> GetCurrentUserResponse:
    return await interactor.execute()


@router.post("/search", status_code=status.HTTP_200_OK)
async def search_users(
    request: SearchUsersRequest,
    interactor: FromDishka[SearchUsers],
    _session_id: Annotated[SessionId, Depends(get_current_user_session_id)],
) -> SearchUsersResponse:
    return await interactor.execute(request)


@router.get("/{user_id}", status_code=status.HTTP_200_OK)
async def get_user_by_id(
    user_id: UserId,
    interactor: FromDishka[GetUserById],
    _session_id: Annotated[SessionId, Depends(get_current_user_session_id)],
) -> GetUserByIdResponse:
    return await interactor.execute(GetUserByIdRequest(user_id=user_id))


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(
    user_id: UserId,
    interactor: FromDishka[DeleteUser],
    _session_id: Annotated[SessionId, Depends(get_current_user_session_id)],
) -> None:
    await interactor.execute(DeleteUserRequest(user_id=user_id))


@router.post("/{user_id}/block", status_code=status.HTTP_204_NO_CONTENT)
async def block_user(
    user_id: UserId,
    interactor: FromDishka[BlockUser],
    _session_id: Annotated[SessionId, Depends(get_current_user_session_id)],
) -> None:
    await interactor.execute(BlockUserRequest(user_id=user_id))


@router.post("/{user_id}/unblock", status_code=status.HTTP_204_NO_CONTENT)
async def unblock_user(
    user_id: UserId,
    interactor: FromDishka[UnblockUser],
    _session_id: Annotated[SessionId, Depends(get_current_user_session_id)],
) -> None:
    await interactor.execute(UnblockUserRequest(user_id=user_id))


@router.put("/{user_id}/password-policy", status_code=status.HTTP_204_NO_CONTENT)
async def update_password_policy(
    user_id: UserId,
    data: Annotated[UpdatePasswordPolicyData, Body()],
    interactor: FromDishka[UpdatePasswordPolicy],
    _session_id: Annotated[SessionId, Depends(get_current_user_session_id)],
) -> None:
    await interactor.execute(UpdatePasswordPolicyRequest(user_id=user_id, **data.model_dump()))
