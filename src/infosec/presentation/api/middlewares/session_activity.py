from collections.abc import Awaitable, Callable
from typing import TYPE_CHECKING, override

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.types import ASGIApp

from infosec.application.interfaces.auth.session_provider import (
    ISessionProvider,
    SessionId,
)
from infosec.presentation.api.dependencies import SESSION_ID_KEY


if TYPE_CHECKING:
    from dishka import AsyncContainer


class SessionActivityMiddleware(BaseHTTPMiddleware):
    def __init__(self, app: ASGIApp) -> None:
        super().__init__(app)
        self._session_provider: ISessionProvider | None = None

    @override
    async def dispatch(
        self,
        request: Request,
        call_next: Callable[[Request], Awaitable[Response]],
    ) -> Response:
        response: Response = await call_next(request)

        raw_session_id: str | None = request.headers.get(SESSION_ID_KEY)
        if raw_session_id and 200 <= response.status_code < 300:
            session_provider: ISessionProvider = await self._get_session_provider(request)
            await session_provider.touch(SessionId(raw_session_id))

        return response

    async def _get_session_provider(self, request: Request) -> ISessionProvider:
        if self._session_provider is not None:
            return self._session_provider

        container: AsyncContainer = request.app.state.dishka_container
        session_provider: ISessionProvider = await container.get(ISessionProvider)
        self._session_provider = session_provider
        return session_provider
