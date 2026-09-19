import time
from collections import defaultdict
from typing import Dict, Tuple
from fastapi import Request, status
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware


class TokenBucketRateLimiter(BaseHTTPMiddleware):
    """
    In-memory token-bucket rate limiter.
    Limits clients by IP address.
    """

    def __init__(self, app, rate: float = 5.0, capacity: float = 10.0):
        super().__init__(app)
        self.rate = rate  # Tokens refilled per second
        self.capacity = capacity  # Maximum burst capacity
        self.buckets: Dict[str, Tuple[float, float]] = defaultdict(lambda: (self.capacity, time.time()))

    def _allow_request(self, client_ip: str) -> bool:
        now = time.time()
        tokens, last_refill = self.buckets[client_ip]

        # Refill tokens based on elapsed time
        elapsed = now - last_refill
        tokens = min(self.capacity, tokens + elapsed * self.rate)

        if tokens >= 1.0:
            self.buckets[client_ip] = (tokens - 1.0, now)
            return True
        else:
            self.buckets[client_ip] = (tokens, now)
            return False

    async def dispatch(self, request: Request, call_next):
        # Exclude health check and documentation routes from rate-limiting
        if request.url.path in ["/healthz", "/docs", "/openapi.json", "/redoc"]:
            return await call_next(request)

        client_ip = request.client.host if request.client else "unknown"

        if not self._allow_request(client_ip):
            return JSONResponse(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                content={"detail": "Rate limit exceeded. Too many requests submitted."},
            )

        return await call_next(request)