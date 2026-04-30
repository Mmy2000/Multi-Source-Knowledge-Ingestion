import time
from collections import defaultdict, deque
from collections.abc import Awaitable, Callable

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware


class SlidingWindowRateLimitMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, limit_per_minute: int) -> None:
        super().__init__(app)
        self.limit = limit_per_minute
        self.requests: dict[str, deque[float]] = defaultdict(deque)

    async def dispatch(
        self, request: Request, call_next: Callable[[Request], Awaitable[Response]]
    ) -> Response:
        now = time.time()
        key = request.client.host if request.client else "anonymous"
        window = self.requests[key]
        while window and now - window[0] > 60:
            window.popleft()
        if len(window) >= self.limit:
            return Response("Rate limit exceeded", status_code=429)
        window.append(now)
        return await call_next(request)
