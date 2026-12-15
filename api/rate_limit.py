import time
from collections import defaultdict, deque
from fastapi import HTTPException


class RateLimiter:
    """
    Sliding-window limit per user, in memory. It resets when the server
    restarts and isn't shared between instances, which is enough to stop one
    person running up a bill; it is not a hard quota.
    """

    def __init__(self, max_calls: int, window_seconds: int):
        self.max_calls = max_calls
        self.window = window_seconds
        self._calls: dict[str, deque] = defaultdict(deque)

    def check(self, user_id: str) -> None:
        now = time.monotonic()
        calls = self._calls[user_id]
        while calls and now - calls[0] > self.window:
            calls.popleft()
        if len(calls) >= self.max_calls:
            raise HTTPException(status_code=429, detail="Too many requests")
        calls.append(now)
