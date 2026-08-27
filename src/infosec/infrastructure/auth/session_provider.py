from datetime import UTC, datetime, timedelta
import secrets
from typing import override

from infosec.application.errors.auth import InvalidSessionError, SessionExpiredError
from infosec.application.interfaces.auth.session_provider import (
    ISessionProvider,
    Session,
    SessionId,
    SessionPayload,
)
from infosec.domain.entities.user import UserId


class InMemorySessionProvider(ISessionProvider):
    def __init__(self, idle_ttl: timedelta, absolute_ttl: timedelta) -> None:
        if idle_ttl <= timedelta(0) or absolute_ttl <= timedelta(0):
            raise ValueError("Session TTLs must be positive")

        self._idle_ttl: timedelta = idle_ttl
        self._absolute_ttl: timedelta = absolute_ttl
        self._sessions: dict[SessionId, Session] = {}

    @override
    async def get_by_id(self, id: SessionId) -> Session:
        session: Session | None = self._sessions.get(id)
        if session is None:
            raise InvalidSessionError(reason="not found")

        if self._is_expired(session):
            self._sessions.pop(id, None)
            raise SessionExpiredError

        return session

    @override
    async def get_user_sessions(self, user_id: UserId) -> list[Session]:
        snapshot: list[Session] = [
            s for s in list(self._sessions.values()) if s.user_id == user_id
        ]

        alive: list[Session] = []
        for session in snapshot:
            if self._is_expired(session):
                self._sessions.pop(session.id, None)
            else:
                alive.append(session)

        return alive

    @override
    async def issue(self, payload: SessionPayload) -> Session:
        session_id: SessionId = SessionId(secrets.token_urlsafe(32))
        now: datetime = datetime.now(tz=UTC)
        session = Session(
            id=session_id,
            user_id=payload.user_id,
            device_name=payload.device_name,
            ip_address=payload.ip_address,
            created_at=now,
            last_activity=now,
        )
        self._sessions[session_id] = session
        return session

    @override
    async def touch(self, id: SessionId) -> None:
        current: Session | None = self._sessions.get(id)

        if current is None:
            return

        if self._is_expired(current):
            self._sessions.pop(id, None)
            return

        self._sessions[id] = current.model_copy(update={"last_activity": datetime.now(tz=UTC)})

    @override
    async def revoke(self, id: SessionId) -> None:
        self._sessions.pop(id, None)

    @override
    async def revoke_all(self, user_id: UserId) -> None:
        to_remove: list[SessionId] = [
            sid for sid, s in list(self._sessions.items()) if s.user_id == user_id
        ]
        for sid in to_remove:
            self._sessions.pop(sid, None)

    def _is_expired(self, session: Session) -> bool:
        now: datetime = datetime.now(tz=UTC)
        if now - session.created_at >= self._absolute_ttl:
            return True
        if now - session.last_activity >= self._idle_ttl:  # noqa: SIM103
            return True
        return False
