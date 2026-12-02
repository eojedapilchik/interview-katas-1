"""Exercise 02: race conditions and Lock.

Implement BoundedCounter so test_ex02_counter.py passes.
Call `race_window()` (via the module: `rw.race_window()`) between reading the current value and
writing the new one; the tests use it to expose missing locks.
"""
from __future__ import annotations

import race_window as rw  # noqa: F401  (use rw.race_window())


class LimitReachedError(Exception):
    pass


class BoundedCounter:
    """A counter that can never go above `limit`."""

    def __init__(self, limit: int) -> None:
        raise NotImplementedError

    def increment(self) -> int:
        """Add 1 and return the new value. Raise LimitReachedError if already at limit."""
        raise NotImplementedError

    def decrement(self) -> int:
        """Subtract 1 (never below 0; raise ValueError at 0). Return the new value."""
        raise NotImplementedError

    @property
    def value(self) -> int:
        raise NotImplementedError
