"""Kata 1 reference solution — phases 1 + 2.

Assumptions stated up front (say these out loud in the interview):
- An instance is identified by its address string, non-empty after strip.
- Duplicate / full / empty are errors -> explicit exceptions, not silent returns.
- Strategy is fixed at construction time.
"""
from __future__ import annotations

import random
import threading
from typing import Protocol, Sequence


class LoadBalancerError(Exception):
    pass


class DuplicateInstanceError(LoadBalancerError):
    pass


class CapacityExceededError(LoadBalancerError):
    pass


class NoInstancesError(LoadBalancerError):
    pass


class UnknownInstanceError(LoadBalancerError):
    pass


class Strategy(Protocol):
    def choose(self, instances: Sequence[str]) -> str: ...


class RandomStrategy:
    def __init__(self, rng: random.Random | None = None) -> None:
        self._rng = rng or random.Random()

    def choose(self, instances: Sequence[str]) -> str:
        return self._rng.choice(instances)


class RoundRobinStrategy:
    """Not thread-safe on its own: the LoadBalancer calls it under its lock."""

    def __init__(self) -> None:
        self._next = 0

    def choose(self, instances: Sequence[str]) -> str:
        instance = instances[self._next % len(instances)]
        self._next += 1
        return instance


class LoadBalancer:
    def __init__(self, strategy: Strategy | None = None, max_instances: int = 10) -> None:
        if max_instances <= 0:
            raise ValueError("max_instances must be positive")
        self._strategy = strategy or RandomStrategy()
        self._max = max_instances
        self._instances: list[str] = []  # list keeps order for round-robin
        self._lock = threading.Lock()

    def register(self, address: str) -> None:
        address = self._validate(address)
        with self._lock:  # check-then-act must be atomic
            if address in self._instances:
                raise DuplicateInstanceError(address)
            if len(self._instances) >= self._max:
                raise CapacityExceededError(f"max {self._max} instances")
            self._instances.append(address)

    def unregister(self, address: str) -> None:
        with self._lock:
            try:
                self._instances.remove(address)
            except ValueError:
                raise UnknownInstanceError(address) from None

    def get(self) -> str:
        with self._lock:
            if not self._instances:
                raise NoInstancesError()
            return self._strategy.choose(self._instances)

    def instances(self) -> list[str]:
        with self._lock:
            return list(self._instances)  # copy: never leak internal state

    @staticmethod
    def _validate(address: str) -> str:
        if not isinstance(address, str) or not address.strip():
            raise ValueError("address must be a non-empty string")
        return address.strip()
