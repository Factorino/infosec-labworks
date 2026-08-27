from datetime import UTC, datetime, timedelta
import secrets
from typing import override

from infosec.application.errors.auth import InvalidTokenError, TokenExpiredError
from infosec.application.interfaces.auth.reset_token_provider import (
    IResetTokenProvider,
    ResetToken,
    ResetTokenData,
    ResetTokenPayload,
)


class InMemoryResetTokenProvider(IResetTokenProvider):
    def __init__(self, ttl: timedelta) -> None:
        if ttl <= timedelta(0):
            raise ValueError("Reset token TTL must be positive")

        self._ttl: timedelta = ttl
        self._tokens: dict[ResetToken, ResetTokenData] = {}

    @override
    async def get_by_token(self, token: ResetToken) -> ResetTokenData:
        token_data: ResetTokenData | None = self._tokens.get(token)
        if token_data is None:
            raise InvalidTokenError(reason="unknown or already used")

        if datetime.now(tz=UTC) >= token_data.expired_at:
            self._tokens.pop(token, None)
            raise TokenExpiredError

        return token_data

    @override
    async def issue(self, payload: ResetTokenPayload) -> ResetTokenData:
        token: ResetToken = ResetToken(secrets.token_urlsafe(32))
        now: datetime = datetime.now(tz=UTC)
        exp: datetime = now + self._ttl
        token_data = ResetTokenData(
            token=token,
            user_id=payload.user_id,
            created_at=now,
            expired_at=exp,
        )
        self._tokens[token] = token_data
        return token_data

    @override
    async def revoke(self, token: ResetToken) -> None:
        self._tokens.pop(token, None)
