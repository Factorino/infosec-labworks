from datetime import timedelta

from pydantic import Field

from infosec.main.config.base import BaseConfig


class RateLimiterConfig(BaseConfig):
    window_seconds: int = 60
    max_attempts_by_username: int = 3
    max_attempts_by_ip: int = 10

    @property
    def window(self) -> timedelta:
        return timedelta(seconds=self.window_seconds)


class SessionProviderConfig(BaseConfig):
    idle_ttl_seconds: int = 15 * 60
    absolute_ttl_seconds: int = 24 * 60 * 60

    @property
    def idle_ttl(self) -> timedelta:
        return timedelta(seconds=self.idle_ttl_seconds)

    @property
    def absolute_ttl(self) -> timedelta:
        return timedelta(seconds=self.absolute_ttl_seconds)


class ResetTokenProviderConfig(BaseConfig):
    ttl_seconds: int = 15 * 60

    @property
    def ttl(self) -> timedelta:
        return timedelta(seconds=self.ttl_seconds)


class AuthConfig(BaseConfig):
    rate_limiter: RateLimiterConfig = Field(default_factory=RateLimiterConfig)
    reset_token_provider: ResetTokenProviderConfig = Field(
        default_factory=ResetTokenProviderConfig
    )
    session_provider: SessionProviderConfig = Field(default_factory=SessionProviderConfig)
