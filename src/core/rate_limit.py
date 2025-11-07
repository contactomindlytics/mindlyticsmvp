"""
Rate limiting por usuario/empresa con fallback en memoria.
"""

import time
from typing import Dict, Tuple, Optional
from fastapi import Request

from .config import settings
from .errors import RateLimitError
from .security import verify_jwt


class InMemoryWindowCounter:
    """Contador en memoria por ventana (minuto y hora)."""

    def __init__(self):
        self.per_minute: Dict[str, Tuple[int, int]] = {}  # key -> (window_start_ts, count)
        self.per_hour: Dict[str, Tuple[int, int]] = {}

    def _tick(self, store: Dict[str, Tuple[int, int]], key: str, window_seconds: int) -> int:
        now = int(time.time())
        window_start, count = store.get(key, (now, 0))
        if now - window_start >= window_seconds:
            window_start, count = now, 0
        count += 1
        store[key] = (window_start, count)
        return count

    def incr_minute(self, key: str) -> int:
        return self._tick(self.per_minute, key, 60)

    def incr_hour(self, key: str) -> int:
        return self._tick(self.per_hour, key, 3600)


class RateLimiter:
    def __init__(self, per_minute: int, per_hour: int):
        self.per_minute = per_minute
        self.per_hour = per_hour
        self.store = InMemoryWindowCounter()
        # Intentar Redis si está disponible y configurado
        self.redis = None
        try:
            import redis.asyncio as redis  # type: ignore
            if settings.redis_url:
                self.redis = redis.from_url(settings.redis_url)
        except Exception:
            self.redis = None

    def _key_for_request(self, request: Request) -> str:
        auth = request.headers.get("Authorization") or ""
        user_id: Optional[str] = None
        company_id: Optional[int] = None
        if auth.lower().startswith("bearer "):
            token = auth.split(" ", 1)[1]
            try:
                payload = verify_jwt(token)
                user_id = str(payload.get("sub")) if payload.get("sub") is not None else None
                company_id = payload.get("company_id")
            except Exception:
                pass
        if user_id and company_id is not None:
            return f"u:{user_id}|c:{company_id}"
        # Fallback por IP
        ip = request.client.host if request.client else "unknown"
        return f"ip:{ip}"

    async def check_async(self, request: Request) -> None:
        key = self._key_for_request(request)
        if self.redis is None:
            m = self.store.incr_minute(key)
            h = self.store.incr_hour(key)
        else:
            # Usar claves separadas con expiración automática
            minute_key = f"rl:m:{key}"
            hour_key = f"rl:h:{key}"
            m = await self.redis.incr(minute_key)
            h = await self.redis.incr(hour_key)
            # Establecer expiración si es la primera vez
            if m == 1:
                await self.redis.expire(minute_key, 60)
            if h == 1:
                await self.redis.expire(hour_key, 3600)
        if m > self.per_minute:
            raise RateLimitError("Rate limit per minute exceeded", details={"key": key, "limit": self.per_minute})
        if h > self.per_hour:
            raise RateLimitError("Rate limit per hour exceeded", details={"key": key, "limit": self.per_hour})


def make_rate_limit_middleware(limiter: RateLimiter):
    async def middleware(request: Request, call_next):
        await limiter.check_async(request)
        return await call_next(request)
    return middleware