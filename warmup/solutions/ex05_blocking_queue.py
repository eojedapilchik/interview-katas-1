from __future__ import annotations

import threading
from collections import deque
from typing import Any


class QueueFull(Exception):
    pass


class QueueEmpty(Exception):
    pass


class BlockingQueue:
    def __init__(self, capacity: int) -> None:
        if capacity <= 0:
            raise ValueError("capacity must be positive")
        self._capacity = capacity
        self._items: deque[Any] = deque()
        lock = threading.Lock()
        self._not_full = threading.Condition(lock)   # two conditions, ONE shared lock
        self._not_empty = threading.Condition(lock)

    def put(self, item: Any, timeout: float | None = None) -> None:
        with self._not_full:
            # wait_for = `while not predicate: wait()` with timeout handling built in
            if not self._not_full.wait_for(lambda: len(self._items) < self._capacity, timeout):
                raise QueueFull()
            self._items.append(item)
            self._not_empty.notify()                  # wake one waiting consumer

    def get(self, timeout: float | None = None) -> Any:
        with self._not_empty:
            if not self._not_empty.wait_for(lambda: len(self._items) > 0, timeout):
                raise QueueEmpty()
            item = self._items.popleft()
            self._not_full.notify()                   # wake one waiting producer
            return item

    def __len__(self) -> int:
        with self._not_empty:
            return len(self._items)
