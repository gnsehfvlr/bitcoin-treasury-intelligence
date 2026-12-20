"""Small per-process request limiter for the public read-only API."""

import time
from collections import deque
from threading import Lock

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse


class SlidingWindowLimiter:
    def __init__(self, limit: int = 120, window_seconds: int = 60):
        self.limit = limit
        self.window_seconds = window_seconds
        self.events: dict[str, deque[float]] = {}
        self.lock = Lock()

    def allow(self, client: str, now: float | None = None) -> bool:
        instant = time.monotonic() if now is None else now
        with self.lock:
            history = self.events.setdefault(client, deque())
            cutoff = instant - self.window_seconds
            while history and history[0] <= cutoff:
                history.popleft()
            if len(history) >= self.limit:
                return False
            history.append(instant)
            # Remove idle clients so a long-running process does not retain them.
            if len(self.events) > 1024:
                self.events = {
                    key: values
                    for key, values in self.events.items()
                    if values and values[-1] > cutoff
                }
            return True


class RateLimitMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, limit: int = 120, window_seconds: int = 60):
        super().__init__(app)
        self.limiter = SlidingWindowLimiter(limit, window_seconds)

    async def dispatch(self, request, call_next):
        client = request.client.host if request.client else "unknown"
        if not self.limiter.allow(client):
            return JSONResponse(
                {"detail": "Request rate limit exceeded"},
                status_code=429,
                headers={"Retry-After": str(self.limiter.window_seconds)},
            )
        return await call_next(request)
