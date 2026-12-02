"""Exercise 06: everything together (a mini-kata, ~30 min).

An event has `seats` seats. Implement TicketOffice so test_ex06_ticket_office.py passes:
- reserve(user, request_id) -> Ticket (frozen dataclass: id, user, request_id).
- One ticket per user (second reserve by the same user -> AlreadyHasTicketError).
- Idempotent: the same request_id again returns the SAME ticket (client retry), even if sold out.
- Sold out -> SoldOutError.
- cancel(ticket_id) frees the seat; unknown/already-cancelled -> TicketNotFoundError.
- Thread-safe. Call rw.race_window() between the availability check and the write.
"""
from __future__ import annotations

from dataclasses import dataclass

import race_window as rw  # noqa: F401


class TicketError(Exception):
    pass


class SoldOutError(TicketError):
    pass


class AlreadyHasTicketError(TicketError):
    pass


class TicketNotFoundError(TicketError):
    pass


@dataclass(frozen=True)
class Ticket:
    id: int
    user: str
    request_id: str


class TicketOffice:
    def __init__(self, seats: int) -> None:
        raise NotImplementedError

    def reserve(self, user: str, request_id: str) -> Ticket:
        raise NotImplementedError

    def cancel(self, ticket_id: int) -> None:
        raise NotImplementedError

    @property
    def available(self) -> int:
        raise NotImplementedError
