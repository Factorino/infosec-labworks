from abc import abstractmethod
from datetime import datetime
from typing import NewType, Protocol

from infosec.application.common.dto.base import DTO
from infosec.domain.entities.user import UserId


ResetToken = NewType("ResetToken", str)


class ResetTokenMeta(DTO):
    created_at: datetime
    expired_at: datetime


class ResetTokenPayload(DTO):
    user_id: UserId


class ResetTokenData(ResetTokenPayload, ResetTokenMeta):
    token: ResetToken


class IResetTokenProvider(Protocol):
    @abstractmethod
    async def get_by_token(self, token: ResetToken) -> ResetTokenData: ...

    @abstractmethod
    async def issue(self, payload: ResetTokenPayload) -> ResetTokenData: ...

    @abstractmethod
    async def revoke(self, token: ResetToken) -> None: ...
