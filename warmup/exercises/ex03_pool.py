"""Exercise 03: bounded resource with Semaphore (the "only N rooms/seats" building block).

Implement ConnectionPool so test_ex03_pool.py passes.
Hint: a BoundedSemaphore(size) limits how many are out; a Lock protects the list of free
connections. Connections are just strings "conn-0" … "conn-{size-1}".
"""
from __future__ import annotations

from contextlib import contextmanager
from typing import Iterator


class PoolExhaustedError(Exception):
    pass


class ConnectionPool:
    def __init__(self, size: int) -> None:
        raise NotImplementedError

    def acquire(self, timeout: float | None = None) -> str:
        """Return a free connection, blocking until one is available.
        Raise PoolExhaustedError if `timeout` seconds pass first."""
        raise NotImplementedError

    def release(self, conn: str) -> None:
        """Return a connection. Raise ValueError if it isn't currently checked out."""
        raise NotImplementedError

    @contextmanager
    def connection(self, timeout: float | None = None) -> Iterator[str]:
        """`with pool.connection() as conn:`: always released, even on exceptions."""
        raise NotImplementedError
        yield  # pragma: no cover

    @property
    def available(self) -> int:
        raise NotImplementedError
