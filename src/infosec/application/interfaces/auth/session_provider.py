from abc import abstractmethod
from datetime import datetime
from typing import NewType, Protocol

from infosec.application.common.dto.base import DTO
from infosec.domain.entities.user import UserId


SessionId = NewType("SessionId", str)


class SessionMeta(DTO):
    created_at: datetime
    last_activity: datetime


class SessionPayload(DTO):
    user_id: UserId
    device_name: str | None = None
    ip_address: str | None = None


class Session(SessionPayload, SessionMeta):
    id: SessionId


class ISessionProvider(Protocol):
    @abstractmethod
    async def get_by_id(self, id: SessionId) -> Session: ...

    @abstractmethod
    async def get_user_sessions(self, user_id: UserId) -> list[Session]: ...

    @abstractmethod
    async def issue(self, payload: SessionPayload) -> Session: ...

    @abstractmethod
    async def touch(self, id: SessionId) -> None: ...

    @abstractmethod
    async def revoke(self, id: SessionId) -> None: ...

    @abstractmethod
    async def revoke_all(self, user_id: UserId) -> None: ...
