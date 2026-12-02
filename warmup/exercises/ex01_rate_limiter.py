"""Exercise 01: YOU WRITE THE TESTS (code is done).

Open test_ex01_rate_limiter.py and implement every TODO test. Practise:
fixtures, parametrize, pytest.raises(match=...), a fake clock.

Rule: a user may make at most `limit` calls within any `window` seconds (sliding window).
"""
from __future__ import annotations

import time
from collections import defaultdict, deque
from typing import Callable


class RateLimiter:
    def __init__(self, limit: int, window: float, clock: Callable[[], float] = time.monotonic):
        if limit <= 0:
            raise ValueError("limit must be positive")
        if window <= 0:
            raise ValueError("window must be positive")
        self._limit = limit
        self._window = window
        self._clock = clock
        self._calls: dict[str, deque[float]] = defaultdict(deque)

    def allow(self, user_id: str) -> bool:
        if not user_id:
            raise ValueError("user_id required")
        now = self._clock()
        calls = self._calls[user_id]
        while calls and calls[0] <= now - self._window:
            calls.popleft()
        if len(calls) >= self._limit:
            return False
        calls.append(now)
        return True
