"""Exercise 05: Condition variables (wait / notify).

Implement a bounded blocking FIFO queue WITHOUT using queue.Queue; use threading.Condition.
- put() blocks while full; get() blocks while empty.
- With a timeout, raise QueueFull / QueueEmpty when it expires.
Hint: one Condition (or two: not_full / not_empty sharing one Lock), `while` loops around wait(),
or cond.wait_for(predicate, timeout).
"""
from __future__ import annotations

from typing import Any


class QueueFull(Exception):
    pass


class QueueEmpty(Exception):
    pass


class BlockingQueue:
    def __init__(self, capacity: int) -> None:
        raise NotImplementedError

    def put(self, item: Any, timeout: float | None = None) -> None:
        raise NotImplementedError

    def get(self, timeout: float | None = None) -> Any:
        raise NotImplementedError

    def __len__(self) -> int:
        raise NotImplementedError
