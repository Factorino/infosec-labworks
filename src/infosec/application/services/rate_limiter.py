from infosec.application.interfaces.auth.rate_limiter import IPRateLimiter, UsernameRateLimiter


class LoginRateLimiter:
    def __init__(
        self,
        username_limiter: UsernameRateLimiter,
        ip_limiter: IPRateLimiter,
        max_attempts_by_username: int,
        max_attempts_by_ip: int,
    ) -> None:
        self._username_limiter: UsernameRateLimiter = username_limiter
        self._ip_limiter: IPRateLimiter = ip_limiter
        self._max_attempts_by_username: int = max_attempts_by_username
        self._max_attempts_by_ip: int = max_attempts_by_ip

    async def is_blocked(self, username: str, ip_address: str | None) -> bool:
        username_attempts: int = await self._username_limiter.get_attempts(username)
        if username_attempts >= self._max_attempts_by_username:
            return True

        if not ip_address:
            return False

        ip_attempts: int = await self._ip_limiter.get_attempts(ip_address)
        return ip_attempts >= self._max_attempts_by_ip

    async def record_failure(self, username: str, ip_address: str | None) -> None:
        await self._username_limiter.increment(username)
        if ip_address:
            await self._ip_limiter.increment(ip_address)

    async def record_success(self, username: str) -> None:
        await self._username_limiter.reset(username)
