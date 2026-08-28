import threading
import time
from collections.abc import Callable

from fastapi import HTTPException, Request, status

from app.core.config import settings


class SlidingWindowRateLimiter:
    """Limitador em memoria, por processo. Suficiente para uma unica instancia da API;
    para rodar com varias replicas, troque por um backend compartilhado (ex.: Redis)."""

    def __init__(self, max_attempts: int, window_seconds: int):
        self.max_attempts = max_attempts
        self.window_seconds = window_seconds
        self._hits: dict[str, list[float]] = {}
        self._lock = threading.Lock()

    def check(self, key: str) -> None:
        now = time.monotonic()
        cutoff = now - self.window_seconds
        with self._lock:
            hits = [t for t in self._hits.get(key, []) if t > cutoff]
            if len(hits) >= self.max_attempts:
                self._hits[key] = hits
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail="Muitas tentativas. Tente novamente em instantes.",
                )
            hits.append(now)
            self._hits[key] = hits


auth_rate_limiter = SlidingWindowRateLimiter(
    max_attempts=settings.RATE_LIMIT_LOGIN_MAX_ATTEMPTS,
    window_seconds=settings.RATE_LIMIT_LOGIN_WINDOW_SECONDS,
)


def rate_limit_by_ip(action: str) -> Callable[[Request], None]:
    """Cada `action` (login, register, password-reset...) tem seu proprio orcamento
    por IP, para que esgotar um endpoint nao bloqueie os demais."""

    def dependency(request: Request) -> None:
        client_ip = request.client.host if request.client else "unknown"
        auth_rate_limiter.check(f"{action}:{client_ip}")

    return dependency
