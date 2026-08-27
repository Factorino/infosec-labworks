from typing import Annotated, Final

from fastapi import Header

from infosec.application.interfaces.auth.session_provider import SessionId


SESSION_ID_KEY: Final[str] = "X-Session-ID"


async def get_current_user_session_id(
    x_session_id: Annotated[SessionId, Header(alias=SESSION_ID_KEY)],
) -> SessionId:
    return x_session_id
