"""Simple in-memory rate limiting for local development."""

import time
from collections import defaultdict, deque


class InMemoryRateLimiter:
    """Limit requests per identity within a rolling time window."""

    def __init__(self, max_requests: int = 20, window_seconds: float = 60.0) -> None:
        if max_requests < 1:
            raise ValueError("max_requests must be at least 1")
        if window_seconds <= 0:
            raise ValueError("window_seconds must be greater than 0")
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self._requests: dict[str, deque[float]] = defaultdict(deque)

    def allow(self, identity_key: str, now: float | None = None) -> bool:
        """Return whether a request is allowed and record it when accepted."""

        current_time = time.monotonic() if now is None else now
        request_times = self._requests[identity_key]
        cutoff = current_time - self.window_seconds
        while request_times and request_times[0] <= cutoff:
            request_times.popleft()

        if len(request_times) >= self.max_requests:
            return False
        request_times.append(current_time)
        return True

    def reset(self, identity_key: str) -> None:
        """Remove tracked requests for one identity."""

        self._requests.pop(identity_key, None)
