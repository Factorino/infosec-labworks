from typing import Annotated

from dishka import FromDishka
from dishka.integrations.fastapi import DishkaRoute
from fastapi import APIRouter, Depends, status

from infosec.application.commands.auth.revoke_all_sessions import (
    RevokeAllSessions,
    RevokeAllSessionsRequest,
)
from infosec.application.commands.auth.revoke_session import RevokeSession, RevokeSessionRequest
from infosec.application.interfaces.auth.session_provider import SessionId
from infosec.application.queries.session.get_user_sessions import (
    GetUserSessions,
    GetUserSessionsRequest,
    GetUserSessionsResponse,
)
from infosec.domain.entities.user import UserId
from infosec.presentation.api.dependencies import get_current_user_session_id


router = APIRouter(prefix="/sessions", tags=["Sessions"], route_class=DishkaRoute)


@router.get("/users/{user_id}", status_code=status.HTTP_200_OK)
async def get_user_sessions(
    user_id: UserId,
    interactor: FromDishka[GetUserSessions],
    _session_id: Annotated[SessionId, Depends(get_current_user_session_id)],
) -> GetUserSessionsResponse:
    return await interactor.execute(GetUserSessionsRequest(user_id=user_id))


@router.delete("/{session_id}", status_code=status.HTTP_204_NO_CONTENT)
async def revoke_session(
    session_id: SessionId,
    interactor: FromDishka[RevokeSession],
    _current_session_id: Annotated[SessionId, Depends(get_current_user_session_id)],
) -> None:
    await interactor.execute(RevokeSessionRequest(session_id=session_id))


@router.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def revoke_all_sessions(
    user_id: UserId,
    interactor: FromDishka[RevokeAllSessions],
    _session_id: Annotated[SessionId, Depends(get_current_user_session_id)],
) -> None:
    await interactor.execute(RevokeAllSessionsRequest(user_id=user_id))
