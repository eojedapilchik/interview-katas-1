from __future__ import annotations

import threading

import race_window as rw


class LimitReachedError(Exception):
    pass


class BoundedCounter:
    def __init__(self, limit: int) -> None:
        if limit <= 0:
            raise ValueError("limit must be positive")
        self._limit = limit
        self._value = 0
        self._lock = threading.Lock()

    def increment(self) -> int:
        with self._lock:  # check (value < limit) and act (write) atomically
            current = self._value
            if current >= self._limit:
                raise LimitReachedError(self._limit)
            rw.race_window()
            self._value = current + 1
            return self._value

    def decrement(self) -> int:
        with self._lock:
            current = self._value
            if current == 0:
                raise ValueError("counter is already 0")
            rw.race_window()
            self._value = current - 1
            return self._value

    @property
    def value(self) -> int:
        with self._lock:
            return self._value
